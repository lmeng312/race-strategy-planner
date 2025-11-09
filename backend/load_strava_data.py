#!/usr/bin/env python3
"""
Convert Strava CSV to format the dashboard can use
"""

import pandas as pd
import json
from datetime import datetime

def convert_strava_for_dashboard(csv_file, output_file, num_recent_workouts=100):
    """Convert Strava CSV to dashboard-compatible JSON format"""
    
    print(f"📊 Loading your Strava data from {csv_file}...")
    df = pd.read_csv(csv_file)
    
    # Sort by date and take most recent workouts
    df['date'] = pd.to_datetime(df['date'])
    df = df.sort_values('date', ascending=False)
    
    # Take recent workouts for performance
    df_recent = df.head(num_recent_workouts).sort_values('date')
    
    print(f"✅ Processing {len(df_recent)} most recent activities")
    print(f"   Date range: {df_recent['date'].min().strftime('%Y-%m-%d')} to {df_recent['date'].max().strftime('%Y-%m-%d')}")
    
    # Convert workouts
    workouts = []
    for _, row in df_recent.iterrows():
        if row['activity_type'] != 'rest' and row['duration_min'] > 0:
            workout = {
                'date': row['date'].strftime('%Y-%m-%d'),
                'activity_type': row['activity_type'],
                'duration_min': int(row['duration_min'])
            }
            
            # Keep distance in miles for imperial units
            if pd.notna(row['distance_miles']) and row['distance_miles'] > 0:
                workout['distance_miles'] = round(row['distance_miles'], 2)
                
            # Keep pace in min/mile for imperial units
            if pd.notna(row.get('avg_pace_min_per_mile')) and row['avg_pace_min_per_mile'] > 0:
                workout['avg_pace_min_per_mile'] = round(row['avg_pace_min_per_mile'], 2)
            
            if pd.notna(row.get('avg_hr_bpm')):
                workout['avg_hr_bpm'] = int(row['avg_hr_bpm'])
            
            if pd.notna(row.get('calories_burned')):
                workout['calories_burned'] = int(row['calories_burned'])
            
            workouts.append(workout)
    
    # Create mock recovery data for dates we have workouts
    # (You can replace this with real data if you have it)
    recovery = []
    nutrition = []
    
    unique_dates = sorted(set([w['date'] for w in workouts]))
    for date in unique_dates:
        recovery.append({
            'date': date,
            'sleep_hours': 7.5,  # Default - update with real data
            'hrv_ms': 60,        # Default - update with real data
            'rhr_bpm': 50        # Default - update with real data
        })
        
        nutrition.append({
            'date': date,
            'calories': 2200,    # Default - update with real data
            'protein_g': 120,
            'carbs_g': 280,
            'fat_g': 70,
            'method': 'manual'
        })
    
    # Create output
    output = {
        'description': f'Your Strava data - {len(df)} total activities',
        'user_id': 'strava_import',
        'date_range_start': df_recent['date'].min().strftime('%Y-%m-%d'),
        'date_range_end': df_recent['date'].max().strftime('%Y-%m-%d'),
        'workouts': workouts,
        'recovery': recovery,
        'nutrition': nutrition
    }
    
    # Save
    with open(output_file, 'w') as f:
        json.dump(output, f, indent=2)
    
    print(f"\n✅ Saved {len(workouts)} workouts to {output_file}")
    print(f"\n📊 Your Data Summary:")
    print(f"   Total activities: {len(df):,}")
    print(f"   Loaded for dashboard: {len(workouts)}")
    print(f"   Activity types:")
    for activity_type, count in df_recent['activity_type'].value_counts().items():
        print(f"      - {activity_type}: {count}")
    
    return output_file

if __name__ == "__main__":
    convert_strava_for_dashboard(
        '/Users/lmeng/fitness-tracker/backend/strava_converted.csv',
        '/Users/lmeng/fitness-tracker/backend/my_strava_data.json',
        num_recent_workouts=100
    )


