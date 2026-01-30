"""
Database models for Race Strategy Planner
SQLAlchemy ORM models for User, Workout, Race, and related data
"""

from sqlalchemy import Column, Integer, String, Float, DateTime, Date, ForeignKey, Text, Boolean
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship
from datetime import datetime

Base = declarative_base()


class User(Base):
    """User model for storing profile and Strava authentication"""
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    strava_user_id = Column(Integer, unique=True, nullable=True, index=True)
    access_token = Column(String(255), nullable=True)
    refresh_token = Column(String(255), nullable=True)
    token_expires_at = Column(Integer, nullable=True)  # Unix timestamp
    weight_lbs = Column(Float, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    workouts = relationship("Workout", back_populates="user", cascade="all, delete-orphan")
    preferences = relationship("UserPreferences", back_populates="user", cascade="all, delete-orphan", uselist=False)
    influencer_sources = relationship("InfluencerSource", back_populates="user", cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<User(id={self.id}, strava_user_id={self.strava_user_id})>"


class Workout(Base):
    """Workout/activity model for storing fitness data from Strava or CSV uploads"""
    __tablename__ = "workouts"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    strava_activity_id = Column(String(50), unique=True, nullable=True, index=True)  # Unique constraint for deduplication
    date = Column(Date, nullable=False, index=True)
    type = Column(String(50), nullable=False)  # Run, Ride, Swim, etc.
    duration_min = Column(Float, nullable=True)
    distance_mi = Column(Float, nullable=True)
    pace_min_mi = Column(Float, nullable=True)  # Minutes per mile
    calories_burned = Column(Integer, nullable=True)
    elevation_gain_ft = Column(Float, nullable=True)
    heart_rate_avg = Column(Integer, nullable=True)
    workout_type = Column(String(50), nullable=True)  # easy, tempo, interval, long_run, race, unknown
    workout_type_confidence = Column(Float, nullable=True)  # 0.0-1.0 confidence score
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    user = relationship("User", back_populates="workouts")
    splits = relationship("WorkoutSplit", back_populates="workout", cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<Workout(id={self.id}, date={self.date}, type={self.type}, strava_id={self.strava_activity_id})>"


# ------------------------------
# Coach Mode Additions
# ------------------------------

class UserPreferences(Base):
    """User preferences for equipment, dietary constraints, and training preferences.

    Single-user mode: one row per user (user_id=1).
    """
    __tablename__ = "user_preferences"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)

    # Comma-separated storage for simplicity; parsed at API boundaries
    equipment_csv = Column(Text, nullable=True)  # e.g., "dumbbells, kettlebell, resistance bands"
    dietary_prefs_csv = Column(Text, nullable=True)  # e.g., "vegetarian, gluten-free"
    
    # Training preferences
    include_cross_training = Column(Boolean, default=False, nullable=False)
    preferred_workout_days_csv = Column(Text, nullable=True)  # e.g., "Monday,Wednesday,Friday"

    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    user = relationship("User", back_populates="preferences")

    def __repr__(self):
        return f"<UserPreferences(user_id={self.user_id})>"


class InfluencerSource(Base):
    """Influencer sources provided by the user (handles or URLs).

    Platform and tags are free-form to keep implementation simple.
    """
    __tablename__ = "influencer_sources"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)

    platform = Column(String(50), nullable=True)  # youtube, instagram, tiktok, blog
    handle = Column(String(255), nullable=True)   # @handle or channel id/name
    url = Column(Text, nullable=True)
    tags_csv = Column(Text, nullable=True)        # e.g., "strength, mobility"

    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    user = relationship("User", back_populates="influencer_sources")

    def __repr__(self):
        return f"<InfluencerSource(platform={self.platform}, handle={self.handle})>"


class Race(Base):
    """Race model for storing goal races"""
    __tablename__ = "races"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    name = Column(String(255), nullable=False)
    date = Column(Date, nullable=False, index=True)
    distance_mi = Column(Float, nullable=False)
    goal_time_seconds = Column(Integer, nullable=False)  # Total seconds
    goal_pace_min_mi = Column(Float, nullable=True)  # Calculated
    location = Column(String(255), nullable=True)
    course_elevation_gain_ft = Column(Float, nullable=True)
    course_url = Column(Text, nullable=True)
    
    # Race-specific training preferences
    include_cross_training = Column(Boolean, default=False, nullable=False)
    preferred_workout_days_csv = Column(Text, nullable=True)  # e.g., "Monday,Wednesday,Friday"
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def __repr__(self):
        return f"<Race(id={self.id}, name={self.name}, date={self.date})>"


class WorkoutSplit(Base):
    """Individual splits/laps from a workout"""
    __tablename__ = "workout_splits"
    
    id = Column(Integer, primary_key=True)
    workout_id = Column(Integer, ForeignKey("workouts.id"), nullable=False, index=True)
    split_number = Column(Integer, nullable=False)  # Split/lap number
    distance_mi = Column(Float, nullable=True)
    duration_min = Column(Float, nullable=True)
    pace_min_mi = Column(Float, nullable=True)
    elevation_gain_ft = Column(Float, nullable=True)
    heart_rate_avg = Column(Integer, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    workout = relationship("Workout", back_populates="splits")
    
    def __repr__(self):
        return f"<WorkoutSplit(id={self.id}, workout_id={self.workout_id}, split_number={self.split_number})>"


class TrainingPlan(Base):
    """Training plan for a specific race"""
    __tablename__ = "training_plans"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    race_id = Column(Integer, ForeignKey("races.id"), nullable=False, index=True)
    plan_start_date = Column(Date, nullable=False)
    plan_data = Column(Text, nullable=True)  # JSON string storing full plan structure
    version = Column(Integer, default=1)  # Track plan revisions
    last_adjusted_date = Column(Date, nullable=True)
    last_adjustment_reason = Column(Text, nullable=True)  # Why last adjustment was made (or "on_track" if no changes)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    race = relationship("Race")
    days = relationship("TrainingPlanDay", back_populates="plan", cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<TrainingPlan(id={self.id}, race_id={self.race_id}, version={self.version})>"


class TrainingPlanDay(Base):
    """Individual day in a training plan"""
    __tablename__ = "training_plan_days"
    
    id = Column(Integer, primary_key=True, index=True)
    plan_id = Column(Integer, ForeignKey("training_plans.id"), nullable=False, index=True)
    date = Column(Date, nullable=False, index=True)
    week_number = Column(Integer, nullable=False)
    day_of_week = Column(String(20), nullable=True)  # Monday, Tuesday, etc.
    workout_type = Column(String(50), nullable=False)  # easy, tempo, interval, long_run, rest, cross_training
    planned_distance_mi = Column(Float, nullable=True)
    planned_pace_min_mi_min = Column(Float, nullable=True)  # Min pace in plan
    planned_pace_min_mi_max = Column(Float, nullable=True)  # Max pace in plan
    planned_duration_min = Column(Float, nullable=True)
    planned_elevation_ft = Column(Float, nullable=True)
    instructions = Column(Text, nullable=True)
    completed = Column(Boolean, default=False)
    actual_workout_id = Column(Integer, ForeignKey("workouts.id"), nullable=True)
    adjustment_reason = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    plan = relationship("TrainingPlan", back_populates="days")
    actual_workout = relationship("Workout")
    
    def __repr__(self):
        return f"<TrainingPlanDay(id={self.id}, plan_id={self.plan_id}, date={self.date}, workout_type={self.workout_type})>"

