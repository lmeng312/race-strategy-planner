"""
Strava API Client
Handles OAuth, activity fetching, token refresh, and webhook management
"""

import os
import requests
from datetime import datetime, timedelta
from typing import Optional, List, Dict, Any
from sqlalchemy.orm import Session
from models import User, Workout, WorkoutSplit
import pytz
from workout_classifier import classify_run_type_with_splits

STRAVA_CLIENT_ID = os.getenv("STRAVA_CLIENT_ID")
STRAVA_CLIENT_SECRET = os.getenv("STRAVA_CLIENT_SECRET")
STRAVA_WEBHOOK_VERIFY_TOKEN = os.getenv("STRAVA_WEBHOOK_VERIFY_TOKEN", "default_verify_token")

STRAVA_AUTH_URL = "https://www.strava.com/oauth/authorize"
STRAVA_TOKEN_URL = "https://www.strava.com/oauth/token"
STRAVA_API_BASE = "https://www.strava.com/api/v3"


class StravaClient:
    """Client for interacting with Strava API"""
    
    @staticmethod
    def get_authorization_url(redirect_uri: str, state: str = "") -> str:
        """
        Generate Strava OAuth authorization URL
        
        Args:
            redirect_uri: Callback URL after authorization
            state: Optional state parameter for CSRF protection
            
        Returns:
            Authorization URL to redirect user to
            
        Raises:
            ValueError: If STRAVA_CLIENT_ID is not configured
        """
        if not STRAVA_CLIENT_ID:
            raise ValueError("STRAVA_CLIENT_ID is not configured. Please set it in your .env file.")
        
        params = {
            "client_id": STRAVA_CLIENT_ID,
            "redirect_uri": redirect_uri,
            "response_type": "code",
            "scope": "activity:read_all",  # Read all activity data
            "state": state
        }
        query_string = "&".join([f"{k}={v}" for k, v in params.items()])
        return f"{STRAVA_AUTH_URL}?{query_string}"
    
    @staticmethod
    def exchange_code_for_tokens(code: str) -> Dict[str, Any]:
        """
        Exchange authorization code for access and refresh tokens
        
        Args:
            code: Authorization code from OAuth callback
            
        Returns:
            Dict with access_token, refresh_token, expires_at, athlete info
        """
        response = requests.post(
            STRAVA_TOKEN_URL,
            data={
                "client_id": STRAVA_CLIENT_ID,
                "client_secret": STRAVA_CLIENT_SECRET,
                "code": code,
                "grant_type": "authorization_code"
            }
        )
        response.raise_for_status()
        return response.json()
    
    @staticmethod
    def refresh_access_token(refresh_token: str) -> Dict[str, Any]:
        """
        Refresh access token using refresh token
        
        Args:
            refresh_token: User's refresh token
            
        Returns:
            Dict with new access_token, refresh_token, expires_at
        """
        response = requests.post(
            STRAVA_TOKEN_URL,
            data={
                "client_id": STRAVA_CLIENT_ID,
                "client_secret": STRAVA_CLIENT_SECRET,
                "refresh_token": refresh_token,
                "grant_type": "refresh_token"
            }
        )
        response.raise_for_status()
        return response.json()
    
    @staticmethod
    def ensure_fresh_token(user: User, db: Session) -> str:
        """
        Ensure user has a valid access token, refresh if needed
        
        Args:
            user: User object from database
            db: Database session
            
        Returns:
            Valid access token
        """
        # Check if token is expired (with 5 min buffer)
        now = int(datetime.utcnow().timestamp())
        if user.token_expires_at and user.token_expires_at < (now + 300):
            # Token expired or expiring soon, refresh it
            token_data = StravaClient.refresh_access_token(user.refresh_token)
            user.access_token = token_data["access_token"]
            user.refresh_token = token_data["refresh_token"]
            user.token_expires_at = token_data["expires_at"]
            db.commit()
            print(f"🔄 Refreshed access token for user {user.id}")
        
        return user.access_token
    
    @staticmethod
    def get_athlete_activities(
        access_token: str,
        after: Optional[int] = None,
        per_page: int = 30,
        page: int = 1
    ) -> List[Dict[str, Any]]:
        """
        Fetch athlete activities from Strava
        
        Args:
            access_token: Valid Strava access token
            after: Unix timestamp to fetch activities after
            per_page: Number of activities per page (max 200)
            page: Page number
            
        Returns:
            List of activity summaries
        """
        headers = {"Authorization": f"Bearer {access_token}"}
        params = {"per_page": per_page, "page": page}
        if after:
            params["after"] = after
        
        response = requests.get(
            f"{STRAVA_API_BASE}/athlete/activities",
            headers=headers,
            params=params
        )
        response.raise_for_status()
        return response.json()
    
    @staticmethod
    def get_activity_details(access_token: str, activity_id: int) -> Dict[str, Any]:
        """
        Fetch detailed activity data from Strava
        
        Args:
            access_token: Valid Strava access token
            activity_id: Strava activity ID
            
        Returns:
            Detailed activity data
        """
        headers = {"Authorization": f"Bearer {access_token}"}
        response = requests.get(
            f"{STRAVA_API_BASE}/activities/{activity_id}",
            headers=headers
        )
        response.raise_for_status()
        return response.json()
    
    @staticmethod
    def store_workout_splits(activity: Dict[str, Any], workout: Workout, db: Session):
        """
        Store splits/laps from Strava activity into database.
        
        Args:
            activity: Strava activity dict with splits_standard and/or laps
            workout: Workout model instance
            db: Database session
        """
        # Store splits_standard (mile/km splits)
        splits = activity.get("splits_standard", [])
        for i, split in enumerate(splits):
            distance_m = split.get("distance", 0)
            moving_time_s = split.get("moving_time", 0)
            distance_mi = distance_m / 1609.34 if distance_m > 0 else None
            duration_min = moving_time_s / 60 if moving_time_s > 0 else None
            pace_min_mi = duration_min / distance_mi if distance_mi and duration_min else None
            elevation_ft = split.get("elevation_difference", 0) * 3.28084 if split.get("elevation_difference") else None
            
            workout_split = WorkoutSplit(
                workout_id=workout.id,
                split_number=i + 1,
                distance_mi=distance_mi,
                duration_min=duration_min,
                pace_min_mi=pace_min_mi,
                elevation_gain_ft=elevation_ft if elevation_ft and elevation_ft > 0 else None,
                heart_rate_avg=split.get("average_heartrate")
            )
            db.add(workout_split)
        
        # Store laps (device-recorded intervals)
        laps = activity.get("laps", [])
        if laps:
            # Start numbering after splits
            start_num = len(splits) + 1
            for i, lap in enumerate(laps):
                distance_m = lap.get("distance", 0)
                moving_time_s = lap.get("moving_time", 0)
                distance_mi = distance_m / 1609.34 if distance_m > 0 else None
                duration_min = moving_time_s / 60 if moving_time_s > 0 else None
                pace_min_mi = duration_min / distance_mi if distance_mi and duration_min else None
                
                workout_split = WorkoutSplit(
                    workout_id=workout.id,
                    split_number=start_num + i,
                    distance_mi=distance_mi,
                    duration_min=duration_min,
                    pace_min_mi=pace_min_mi,
                    heart_rate_avg=lap.get("average_heartrate")
                )
                db.add(workout_split)
    
    @staticmethod
    def activity_to_workout(activity: Dict[str, Any], user_id: int, db: Optional[Session] = None, goal_race_pace: Optional[float] = None) -> Workout:
        """
        Convert Strava activity data to Workout model
        
        Args:
            activity: Strava activity dict
            user_id: User ID to associate workout with
            
        Returns:
            Workout model instance
        """
        # Use start_date_local if available (preserves local date), otherwise parse UTC and convert
        if "start_date_local" in activity:
            # Parse local date directly to avoid timezone issues
            # Strava's start_date_local is in format like "2024-11-01T12:00:00Z" but represents local time
            local_date_str = activity["start_date_local"]
            # Remove timezone indicator if present (it's misleading - the time is already local)
            if local_date_str.endswith("Z"):
                local_date_str = local_date_str[:-1]
            
            # Extract date directly from the string to avoid any timezone interpretation issues
            # Format is "YYYY-MM-DDTHH:MM:SS", so we can just take the first 10 characters
            date_part = local_date_str.split('T')[0]  # Get "YYYY-MM-DD" part
            workout_date = datetime.strptime(date_part, '%Y-%m-%d').date()
        else:
            # Fallback: parse UTC date and convert to Pacific Time
            # Strava's start_date is in UTC
            start_date_utc_str = activity["start_date"]
            if start_date_utc_str.endswith("Z"):
                start_date_utc_str = start_date_utc_str[:-1] + "+00:00"
            
            start_date_utc = datetime.fromisoformat(start_date_utc_str)
            
            # Convert UTC to Pacific Time
            utc_tz = pytz.UTC
            pt_tz = pytz.timezone('America/Los_Angeles')
            start_date_utc = utc_tz.localize(start_date_utc) if start_date_utc.tzinfo is None else start_date_utc.replace(tzinfo=utc_tz)
            start_date_pt = start_date_utc.astimezone(pt_tz)
            workout_date = start_date_pt.date()
            print(f"⚠️  Warning: Using UTC date for activity {activity.get('id')} - converted to PT")
        
        # Calculate pace if distance and duration available
        distance_mi = activity.get("distance", 0) / 1609.34  # meters to miles
        duration_min = activity.get("moving_time", 0) / 60  # seconds to minutes
        pace_min_mi = duration_min / distance_mi if distance_mi > 0 else None
        
        # Convert elevation to feet
        elevation_ft = activity.get("total_elevation_gain", 0) * 3.28084  # meters to feet
        
        # Classify workout type using splits/laps if available
        workout_type = None
        workout_type_confidence = None
        if activity.get("type") == "Run":
            # Get user baselines if available (could be passed in or calculated)
            user_baselines = {}  # TODO: Calculate from recent workouts
            classification = classify_run_type_with_splits(activity, user_baselines, goal_race_pace)
            workout_type = classification.get("workout_type", "unknown")
            workout_type_confidence = classification.get("confidence", 0.5)
        
        workout = Workout(
            user_id=user_id,
            strava_activity_id=str(activity["id"]),
            date=workout_date,
            type=activity.get("type", "Run"),
            duration_min=duration_min if duration_min > 0 else None,
            distance_mi=distance_mi if distance_mi > 0 else None,
            pace_min_mi=pace_min_mi,
            calories_burned=activity.get("calories"),
            elevation_gain_ft=elevation_ft if elevation_ft > 0 else None,
            heart_rate_avg=activity.get("average_heartrate"),
            workout_type=workout_type,
            workout_type_confidence=workout_type_confidence
        )
        
        # Store splits if database session provided
        # Only add to session if db is provided (for new workouts)
        if db:
            db.add(workout)
            db.flush()  # Get workout.id
            StravaClient.store_workout_splits(activity, workout, db)
        
        return workout
    
    @staticmethod
    def sync_recent_activities(user: User, db: Session, days: int = 30) -> int:
        """
        Sync recent activities from Strava
        
        Args:
            user: User object
            db: Database session
            days: Number of days to sync (default 30)
            
        Returns:
            Number of new activities imported
        """
        # Get fresh token
        access_token = StravaClient.ensure_fresh_token(user, db)
        
        # Calculate after timestamp (30 days ago)
        after_timestamp = int((datetime.utcnow() - timedelta(days=days)).timestamp())
        
        # Fetch activity summaries first (for efficiency)
        activities = StravaClient.get_athlete_activities(
            access_token,
            after=after_timestamp,
            per_page=100
        )
        
        # Get goal race pace for better classification
        from models import Race
        from sqlalchemy import and_
        today = datetime.now().date()
        upcoming_race = db.query(Race).filter(
            Race.user_id == user.id,
            Race.date >= today
        ).order_by(Race.date.asc()).first()
        goal_race_pace = upcoming_race.goal_pace_min_mi if upcoming_race else None
        
        new_count = 0
        updated_count = 0
        errors = []
        
        for summary in activities:
            # Check if activity already exists
            existing = db.query(Workout).filter(
                and_(
                    Workout.user_id == user.id,
                    Workout.strava_activity_id == str(summary["id"])
                )
            ).first()
            
            try:
                # Fetch detailed activity data (includes calories and start_date_local)
                detailed_activity = StravaClient.get_activity_details(access_token, summary["id"])
                
                if existing:
                    # Update existing workout with latest data and classification
                    # Don't add to session - just use it to get the data
                    workout = StravaClient.activity_to_workout(detailed_activity, user.id, None, goal_race_pace)
                    # Update all fields from the new workout data
                    existing.date = workout.date
                    existing.type = workout.type
                    existing.duration_min = workout.duration_min
                    existing.distance_mi = workout.distance_mi
                    existing.pace_min_mi = workout.pace_min_mi
                    existing.calories_burned = workout.calories_burned
                    existing.elevation_gain_ft = workout.elevation_gain_ft
                    existing.heart_rate_avg = workout.heart_rate_avg
                    existing.workout_type = workout.workout_type  # Update classification
                    existing.workout_type_confidence = workout.workout_type_confidence
                    
                    # Update splits - delete old ones and add new ones
                    db.query(WorkoutSplit).filter(WorkoutSplit.workout_id == existing.id).delete()
                    StravaClient.store_workout_splits(detailed_activity, existing, db)
                    updated_count += 1
                else:
                    # Create new workout with detailed data
                    workout = StravaClient.activity_to_workout(detailed_activity, user.id, db, goal_race_pace)
                    new_count += 1
                    
            except Exception as e:
                error_msg = f"Failed to sync activity {summary.get('id', 'unknown')}: {str(e)}"
                print(f"⚠️  {error_msg}")
                errors.append(error_msg)
                # Rollback this transaction to clear any partial state
                db.rollback()
                # Continue with next activity
                continue
        
        # Commit all successful changes
        try:
            db.commit()
        except Exception as e:
            db.rollback()
            raise Exception(f"Failed to commit sync changes: {str(e)}")
        if updated_count > 0:
            print(f"✅ Synced {new_count} new activities and updated {updated_count} existing activities from Strava")
        else:
            print(f"✅ Synced {new_count} new activities from Strava")
        return new_count
    
    @staticmethod
    def subscribe_to_webhooks(callback_url: str) -> Dict[str, Any]:
        """
        Subscribe to Strava webhooks
        
        Args:
            callback_url: Full URL for webhook endpoint
            
        Returns:
            Subscription data including subscription_id
        """
        response = requests.post(
            f"{STRAVA_API_BASE}/push_subscriptions",
            data={
                "client_id": STRAVA_CLIENT_ID,
                "client_secret": STRAVA_CLIENT_SECRET,
                "callback_url": callback_url,
                "verify_token": STRAVA_WEBHOOK_VERIFY_TOKEN
            }
        )
        response.raise_for_status()
        return response.json()
    
    @staticmethod
    def list_webhook_subscriptions() -> List[Dict[str, Any]]:
        """List all active webhook subscriptions"""
        response = requests.get(
            f"{STRAVA_API_BASE}/push_subscriptions",
            params={
                "client_id": STRAVA_CLIENT_ID,
                "client_secret": STRAVA_CLIENT_SECRET
            }
        )
        response.raise_for_status()
        return response.json()
    
    @staticmethod
    def delete_webhook_subscription(subscription_id: int):
        """Delete a webhook subscription"""
        response = requests.delete(
            f"{STRAVA_API_BASE}/push_subscriptions/{subscription_id}",
            params={
                "client_id": STRAVA_CLIENT_ID,
                "client_secret": STRAVA_CLIENT_SECRET
            }
        )
        response.raise_for_status()
        print(f"✅ Deleted webhook subscription {subscription_id}")


