#!/usr/bin/env python3
"""
Analyze your Strava data with the AI Health Tracker
"""

import pandas as pd
import requests
import json
from datetime import datetime, timedelta

def analyze_strava_data(csv_file, months_back=3):
    """Analyze recent data from converted Strava CSV"""
    
    print(f"📊 Loading data from {csv_file}...")
    df = pd.read_csv(csv_file)
    
    # Filter to recent data (last N months)
    cutoff_date = (datetime.now() - timedelta(days=months_back*30)).strftime('%Y-%m-%d')
    df_recent = df[df['date'] >= cutoff_date].copy()
    
    print(f"✅ Found {len(df_recent)} activities in last {months_back} months")
    print(f"   Date range: {df_recent['date'].min()} to {df_recent['date'].max()}")
    
    # Prepare workouts
    workouts = []
    for _, row in df_recent.iterrows():
        if row['activity_type'] != 'rest' and row['duration_min'] > 0:
            workout = {
                'date': row['date'],
                'activity_type': row['activity_type'],
                'duration_min': int(row['duration_min']),
            }
            
            if pd.notna(row['distance_miles']) and row['distance_miles'] > 0:
                workout['distance_km'] = round(row['distance_miles'] * 1.60934, 2)  # Convert to km for API
            
            if pd.notna(row['avg_pace_min_per_mile']) and row['avg_pace_min_per_mile'] > 0:
                # Convert pace from min/mile to min/km
                workout['avg_pace_min_per_km'] = round(row['avg_pace_min_per_mile'] / 1.60934, 2)
            
            if pd.notna(row['avg_hr_bpm']):
                workout['avg_hr_bpm'] = int(row['avg_hr_bpm'])
            
            if pd.notna(row['calories_burned']):
                workout['calories_burned'] = int(row['calories_burned'])
            
            workouts.append(workout)
    
    # Mock recovery data (you can add actual sleep/HRV data if you have it)
    recovery = []
    unique_dates = sorted(df_recent['date'].unique())
    for date in unique_dates[-30:]:  # Last 30 days
        recovery.append({
            'date': date,
            'sleep_hours': 7.5,  # Placeholder
            'hrv_ms': 60,        # Placeholder
            'rhr_bpm': 50        # Placeholder
        })
    
    # Mock nutrition (placeholder)
    nutrition = []
    for date in unique_dates[-30:]:
        nutrition.append({
            'date': date,
            'calories': 2200,
            'protein_g': 120,
            'carbs_g': 280,
            'fat_g': 70,
            'method': 'manual'
        })
    
    # Prepare API request
    request_data = {
        'workouts': workouts[:100],  # Send last 100 workouts to avoid timeout
        'recovery': recovery,
        'nutrition': nutrition
    }
    
    print(f"\n🤖 Sending {len(request_data['workouts'])} workouts to AI for analysis...")
    print(f"   (Last {len(request_data['workouts'])} activities)")
    
    # Call API
    response = requests.post(
        'http://localhost:8001/api/analyze-health',
        json=request_data,
        timeout=120
    )
    
    if response.status_code == 200:
        result = response.json()
        
        print(f"\n{'='*70}")
        print(f"🏃 AI HEALTH TRACKER ANALYSIS")
        print(f"{'='*70}\n")
        
        print(f"📊 READINESS SCORE: {result.get('readiness_score', 'N/A')}/10\n")
        
        print(f"🏃 ACTIVITY SUMMARY:")
        print(f"{result.get('activity_summary', 'N/A')[:500]}...\n")
        
        print(f"💤 RECOVERY SUMMARY:")
        print(f"{result.get('recovery_summary', 'N/A')[:500]}...\n")
        
        print(f"🍽️ NUTRITION SUMMARY:")
        print(f"{result.get('nutrition_summary', 'N/A')[:500]}...\n")
        
        print(f"💡 KEY INSIGHTS:")
        for insight in result.get('insights', []):
            print(f"{insight[:500]}...\n")
        
        if result.get('correlations'):
            print(f"🔗 CORRELATIONS:")
            for corr in result['correlations']:
                print(f"   - {corr.get('factor')}: r={corr.get('correlation'):.2f} ({corr.get('strength')})")
        
        print(f"\n{'='*70}")
        
        # Save full result
        with open('analysis_result.json', 'w') as f:
            json.dump(result, f, indent=2)
        print(f"\n✅ Full analysis saved to: analysis_result.json")
        
    else:
        print(f"❌ Error: {response.status_code}")
        print(response.text)

if __name__ == "__main__":
    analyze_strava_data('strava_converted.csv', months_back=6)


