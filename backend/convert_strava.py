#!/usr/bin/env python3
"""
Convert Strava activities CSV to Race Strategy Planner format
"""

import pandas as pd
from datetime import datetime
import sys

def convert_strava_to_race_strategy(input_file, output_file):
    """Convert Strava CSV to race strategy planner format"""
    
    # Read Strava CSV
    print(f"Reading {input_file}...")
    df = pd.read_csv(input_file)
    
    print(f"Found {len(df)} activities")
    
    # Create new dataframe with race strategy planner format
    race_data = []
    
    for idx, row in df.iterrows():
        try:
            # Parse activity date
            date_str = row['Activity Date']
            # Format: "Jan 26, 2020, 5:25:56 PM"
            date_obj = datetime.strptime(date_str, "%b %d, %Y, %I:%M:%S %p")
            date = date_obj.strftime("%Y-%m-%d")
            
            # Activity type (convert to lowercase)
            activity_type = str(row['Activity Type']).lower()
            if 'run' in activity_type:
                activity_type = 'running'
            elif 'ride' in activity_type or 'bike' in activity_type:
                activity_type = 'cycling'
            elif 'swim' in activity_type:
                activity_type = 'swimming'
            elif 'walk' in activity_type or 'hike' in activity_type:
                activity_type = 'walking'
            elif 'strength' in activity_type or 'workout' in activity_type:
                activity_type = 'strength'
            else:
                activity_type = 'other'
            
            # Duration (Moving Time in seconds, convert to minutes)
            # Use column name instead of index
            moving_time = row.get('Moving Time', 0)
            if pd.isna(moving_time):
                moving_time = 0
            duration_min = int(moving_time / 60) if moving_time > 0 else 0
            
            # Distance (in meters, convert to MILES)
            # Try both column names - Strava uses duplicate columns
            distance = row.get('Distance.1', row.get('Distance', 0))
            if pd.isna(distance):
                distance = 0
            distance_miles = round(distance / 1609.34, 2) if distance > 0 else 0
            
            # Calculate pace (min/mile) for running/walking
            avg_pace_min_per_mile = 0
            if distance_miles > 0 and duration_min > 0 and activity_type in ['running', 'walking']:
                avg_pace_min_per_mile = round(duration_min / distance_miles, 2)
            
            # Average speed (for cycling) - convert m/s to MPH
            avg_speed = row.get('Average Speed', 0)
            if pd.isna(avg_speed):
                avg_speed = 0
            avg_speed_mph = round(avg_speed * 2.23694, 2) if avg_speed > 0 else 0
            
            # Heart rate
            avg_hr = row.get('Average Heart Rate', None)
            if pd.notna(avg_hr) and avg_hr > 0:
                avg_hr_bpm = int(avg_hr)
            else:
                avg_hr_bpm = None
            
            # Calories
            calories = row.get('Calories', 0)
            if pd.isna(calories):
                calories = 0
            calories_burned = int(calories) if calories > 0 else None
            
            # Create record (IMPERIAL UNITS)
            record = {
                'date': date,
                'activity_type': activity_type,
                'duration_min': duration_min,
                'distance_miles': distance_miles,
                'avg_pace_min_per_mile': avg_pace_min_per_mile if avg_pace_min_per_mile > 0 else None,
                'avg_speed_mph': avg_speed_mph if avg_speed_mph > 0 else None,
                'avg_hr_bpm': avg_hr_bpm,
                'calories_burned': calories_burned,
                # Leave nutrition/recovery fields empty
                'sleep_hours': None,
                'hrv_ms': None,
                'rhr_bpm': None,
                'weight_lbs': None,
                'calories_intake': None,
                'protein_g': None,
                'carbs_g': None,
                'fat_g': None
            }
            
            race_data.append(record)
            
        except Exception as e:
            print(f"Warning: Skipping row {idx} due to error: {e}")
            continue
    
    # Create DataFrame
    race_df = pd.DataFrame(race_data)
    
    # Sort by date
    race_df = race_df.sort_values('date')
    
    # Save to CSV
    race_df.to_csv(output_file, index=False)
    print(f"\n✅ Converted {len(race_df)} activities")
    print(f"✅ Saved to: {output_file}")
    
    # Show summary
    print(f"\n📊 Summary:")
    print(f"   Date range: {race_df['date'].min()} to {race_df['date'].max()}")
    print(f"   Activity types:")
    for activity_type, count in race_df['activity_type'].value_counts().items():
        print(f"      - {activity_type}: {count}")
    
    return race_df


if __name__ == "__main__":
    # Default paths - can be overridden via command line arguments
    import os
    default_input = os.path.expanduser("~/Downloads/export_*/activities.csv")
    default_output = os.path.join(os.path.dirname(__file__), "strava_converted.csv")
    
    # Allow command line arguments
    if len(sys.argv) > 1:
        input_file = sys.argv[1]
    else:
        # Try to find Strava export in Downloads
        import glob
        matches = glob.glob(os.path.expanduser("~/Downloads/export_*/activities.csv"))
        if matches:
            input_file = matches[0]
            print(f"Found Strava export: {input_file}")
        else:
            print("Usage: python convert_strava.py <input_csv_file> [output_csv_file]")
            print(f"Or place your Strava export at: ~/Downloads/export_*/activities.csv")
            sys.exit(1)
    
    if len(sys.argv) > 2:
        output_file = sys.argv[2]
    else:
        output_file = default_output
    
    df = convert_strava_to_race_strategy(input_file, output_file)
    
    print(f"\n🎉 Ready to upload!")
    print(f"\nPreview (first 5 rows):")
    print(df[['date', 'activity_type', 'duration_min', 'distance_miles', 'avg_pace_min_per_mile']].head())

