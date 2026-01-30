"""
Database Initialization Script
Creates tables for Race Strategy Planner and optionally migrates existing JSON data to PostgreSQL
"""

import os
import json
from datetime import datetime
from pathlib import Path
from database import init_db, get_db
from models import User, Workout, Race, WorkoutSplit

def migrate_json_data():
    """Migrate existing JSON data files to PostgreSQL"""
    
    with get_db() as db:
        # Create default user (single-user mode)
        user = db.query(User).filter(User.id == 1).first()
        if not user:
            user = User(id=1, weight_lbs=150.0)  # Default weight, can be updated in settings
            db.add(user)
            db.commit()
            print("✅ Created default user (ID=1)")
        
        # Note: Strava data is now synced via API/webhooks, not from JSON files
        # Users can connect their Strava account via /auth/strava/login
        

def main():
    """Main initialization function"""
    print("🚀 Initializing database...")
    
    # Create all tables
    init_db()
    
    # Migrate existing data
    print("\n📦 Migrating existing JSON data...")
    migrate_json_data()
    
    print("\n✅ Database initialization complete!")
    print("💡 You can now start the server with: python race_strategy_main.py")


if __name__ == "__main__":
    main()


