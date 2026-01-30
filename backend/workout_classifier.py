"""
Workout Classification Module
Analyzes Strava activity data to classify workout types using splits, laps, and segments.
"""

from typing import List, Dict, Any, Optional
from collections import Counter


def analyze_pace_variability(splits: List[dict]) -> dict:
    """
    Analyze pace variability across splits to identify workout type.
    
    Args:
        splits: List of split dicts from Strava API
    
    Returns:
        Dict with variability metrics and workout type inference
    """
    if not splits or len(splits) < 3:
        return {"variability": "insufficient_data"}
    
    # Extract paces from splits
    paces = []
    for split in splits:
        distance_m = split.get("distance", 0)
        moving_time_s = split.get("moving_time", 0)
        if distance_m > 0 and moving_time_s > 0:
            pace_min_mi = (moving_time_s / 60) / (distance_m / 1609.34)
            paces.append(pace_min_mi)
    
    if len(paces) < 3:
        return {"variability": "insufficient_data"}
    
    # Calculate statistics
    avg_pace = sum(paces) / len(paces)
    pace_std = (sum((p - avg_pace)**2 for p in paces) / len(paces)) ** 0.5
    pace_cv = (pace_std / avg_pace) * 100  # Coefficient of variation (%)
    
    # Detect pattern: Check if paces alternate (intervals) vs. random variation
    # Intervals typically show: fast, slow, fast, slow pattern
    # Random variation (hills, traffic) shows: random up/down
    pattern_type = "random"
    if len(paces) >= 4:
        # Check for alternating pattern: compare every other split
        fast_splits = [paces[i] for i in range(0, len(paces), 2)]  # Even indices
        slow_splits = [paces[i] for i in range(1, len(paces), 2)]  # Odd indices
        
        if len(fast_splits) >= 2 and len(slow_splits) >= 2:
            avg_fast = sum(fast_splits) / len(fast_splits)
            avg_slow = sum(slow_splits) / len(slow_splits)
            
            # If fast splits are consistently faster and slow splits consistently slower
            # This suggests structured intervals
            if avg_fast < avg_slow * 0.90:  # Fast splits are >10% faster
                # Check consistency within each group
                fast_std = (sum((p - avg_fast)**2 for p in fast_splits) / len(fast_splits)) ** 0.5
                slow_std = (sum((p - avg_slow)**2 for p in slow_splits) / len(slow_splits)) ** 0.5
                
                if fast_std / avg_fast < 0.10 and slow_std / avg_slow < 0.10:  # Low variation within groups
                    pattern_type = "alternating"
    
    # Identify pattern
    if pace_cv > 20:
        # High variability - check if it's structured (intervals) or random (terrain)
        if pattern_type == "alternating":
            return {
                "variability": "high",
                "coefficient_of_variation": round(pace_cv, 2),
                "inferred_type": "interval",
                "pattern": "Alternating fast/slow segments detected (structured intervals)"
            }
        else:
            return {
                "variability": "high",
                "coefficient_of_variation": round(pace_cv, 2),
                "inferred_type": "varied_terrain",
                "pattern": "High pace variation (likely terrain, traffic, or hills)"
            }
    elif pace_cv > 10:
        # Moderate variability - could be tempo with some variation
        return {
            "variability": "moderate",
            "coefficient_of_variation": round(pace_cv, 2),
            "inferred_type": "tempo_or_varied",
            "pattern": "Some pace variation detected"
        }
    else:
        # Low variability - steady state (easy, long run, or tempo)
        return {
            "variability": "low",
            "coefficient_of_variation": round(pace_cv, 2),
            "inferred_type": "steady_state",
            "pattern": "Consistent pace throughout"
        }


def analyze_laps(laps: List[dict]) -> dict:
    """
    Analyze lap data to identify interval workout structure.
    
    Args:
        laps: List of lap dicts from Strava API
    
    Returns:
        Dict with interval structure and workout type
    """
    if not laps or len(laps) < 2:
        return {"structure": "no_laps"}
    
    # Group laps by distance (to find repeated intervals)
    lap_distances = [lap.get("distance", 0) for lap in laps]
    lap_times = [lap.get("moving_time", 0) for lap in laps]
    
    # Check for repeated intervals
    # If multiple laps have similar distance, it's likely intervals
    distance_counts = Counter([round(d, 0) for d in lap_distances if d > 0])
    
    # Find most common lap distance
    if distance_counts:
        most_common_dist = max(distance_counts, key=distance_counts.get)
        count = distance_counts[most_common_dist]
        
        if count >= 3:  # At least 3 repeats
            # Calculate average pace for these intervals
            interval_laps = [l for l in laps if round(l.get("distance", 0), 0) == most_common_dist]
            interval_paces = []
            for lap in interval_laps:
                dist_mi = lap.get("distance", 0) / 1609.34
                time_min = lap.get("moving_time", 0) / 60
                if dist_mi > 0:
                    interval_paces.append(time_min / dist_mi)
            
            avg_interval_pace = sum(interval_paces) / len(interval_paces) if interval_paces else None
            
            return {
                "structure": "intervals",
                "interval_distance_m": most_common_dist,
                "interval_distance_mi": round(most_common_dist / 1609.34, 2),
                "number_of_repeats": count,
                "average_interval_pace": round(avg_interval_pace, 2) if avg_interval_pace else None,
                "inferred_type": "interval"
            }
    
    return {
        "structure": "varied",
        "inferred_type": "unknown"
    }


def analyze_segment_efforts(segment_efforts: List[dict]) -> dict:
    """
    Analyze segment efforts to identify workout characteristics.
    
    Args:
        segment_efforts: List of segment effort dicts from Strava API
    
    Returns:
        Dict with segment insights
    """
    if not segment_efforts:
        return {"segments": "none"}
    
    # Check for common segment types
    segment_names = []
    for effort in segment_efforts:
        # Segment name might be in different fields
        name = effort.get("name", "") or effort.get("segment", {}).get("name", "")
        if name:
            segment_names.append(name.lower())
    
    insights = {
        "has_track": any("track" in name or "400m" in name or "800m" in name for name in segment_names),
        "has_hills": any("hill" in name or "climb" in name for name in segment_names),
        "segment_count": len(segment_efforts),
        "segment_names": segment_names
    }
    
    return insights


def calculate_average_pace(activity: Dict[str, Any]) -> Optional[float]:
    """Calculate average pace from activity data."""
    distance_m = activity.get("distance", 0)
    moving_time_s = activity.get("moving_time", 0)
    
    if distance_m > 0 and moving_time_s > 0:
        distance_mi = distance_m / 1609.34
        time_min = moving_time_s / 60
        return time_min / distance_mi if distance_mi > 0 else None
    return None


def classify_run_type_basic(activity: dict, user_baselines: dict, goal_race_pace: Optional[float]) -> str:
    """
    Basic classification using activity name, workout_type, and pace.
    Fallback method when splits/laps are not available.
    """
    # Check Strava workout_type FIRST - this is the most reliable signal
    # Strava workout_type values:
    # 0 = default/not set
    # 1 = race
    # 2 = long run
    # 3 = workout (intervals, tempo, etc.)
    workout_type = activity.get("workout_type")
    if workout_type == 1:
        return "race"
    if workout_type == 2:
        return "long_run"
    if workout_type == 3:
        # Strava marked this as a workout - could be intervals, tempo, etc.
        # Check name for more specific classification
        name = (activity.get("name") or "").lower()
        if any(word in name for word in ["interval", "repeats", "track", "fartlek"]):
            return "interval"
        if any(word in name for word in ["tempo", "threshold", "sustained"]):
            return "tempo"
        # If Strava says it's a workout but no specific name, default to "tempo"
        # (most common structured workout type)
        return "tempo"
    
    # Check activity name keywords
    name = (activity.get("name") or "").lower()
    if any(word in name for word in ["race", "marathon", "half", "5k", "10k"]):
        return "race"
    if any(word in name for word in ["interval", "repeats", "track", "fartlek"]):
        return "interval"
    if any(word in name for word in ["tempo", "threshold", "sustained"]):
        return "tempo"
    if any(word in name for word in ["long", "lsd"]):
        return "long_run"
    if any(word in name for word in ["easy", "recovery", "jog"]):
        return "easy"
    
    # Pace-based classification
    pace = calculate_average_pace(activity)
    if pace and goal_race_pace:
        pace_diff_pct = abs(pace - goal_race_pace) / goal_race_pace
        if pace_diff_pct <= 0.03:
            return "goal_pace"
        if pace > goal_race_pace * 1.25:
            return "easy"
    
    # Distance-based fallback - be more conservative
    distance_mi = activity.get("distance", 0) / 1609.34
    
    # Only classify as interval if we have strong signals (name keywords, laps, etc.)
    # Don't default short runs to interval just because they're fast
    if distance_mi > 10:
        return "long_run"
    
    # For short runs without clear signals, default to "easy" or "run" rather than "interval"
    # Intervals require explicit evidence (name, laps, high variability with rest periods)
    if distance_mi < 3:
        # Only classify as interval if pace is significantly faster AND we have other signals
        if pace and goal_race_pace and pace < goal_race_pace * 0.90:  # More aggressive threshold
            # Still need additional evidence - check if name suggests it
            if any(word in name for word in ["interval", "repeats", "track", "fartlek", "speed"]):
                return "interval"
            # Otherwise, could be tempo or just a fast short run
            if pace < goal_race_pace * 0.95:
                return "tempo"  # More likely tempo than interval
        return "easy"  # Default short runs to easy unless proven otherwise
    
    # Medium distance runs (3-10 miles) - default to "run" or classify by pace
    if pace and goal_race_pace:
        pace_ratio = pace / goal_race_pace
        if pace_ratio > 1.20:
            return "easy"
        elif pace_ratio < 0.95:
            return "tempo"  # Fast but not necessarily interval
    
    return "run"  # Default to generic "run" rather than "unknown"


def classify_run_type_with_splits(
    activity: dict, 
    user_baselines: Optional[dict] = None, 
    goal_race_pace: Optional[float] = None
) -> dict:
    """
    Enhanced classification using splits, laps, and segments.
    Prioritizes Strava's workout_type field when available.
    
    Args:
        activity: Strava activity dict
        user_baselines: Dict with 'best_5k_pace', 'avg_easy_pace', etc.
        goal_race_pace: User's goal race pace in min/mile
    
    Returns:
        Dict with classification and confidence score
    """
    if user_baselines is None:
        user_baselines = {}
    
    # PRIORITY 1: Check Strava's workout_type field FIRST - most reliable
    # Strava workout_type values:
    # 0 = default/not set
    # 1 = race
    # 2 = long run
    # 3 = workout (intervals, tempo, etc.)
    strava_workout_type = activity.get("workout_type")
    if strava_workout_type == 1:
        return {
            "workout_type": "race",
            "confidence": 0.95,
            "split_analysis": {},
            "lap_analysis": {},
            "segment_analysis": {},
            "classification_reason": "Strava classified as race"
        }
    if strava_workout_type == 2:
        return {
            "workout_type": "long_run",
            "confidence": 0.95,
            "split_analysis": {},
            "lap_analysis": {},
            "segment_analysis": {},
            "classification_reason": "Strava classified as long run"
        }
    if strava_workout_type == 3:
        # Strava marked this as a workout - could be intervals, tempo, etc.
        # Use name and other signals to refine, but trust Strava's "workout" classification
        name = (activity.get("name") or "").lower()
        if any(word in name for word in ["interval", "repeats", "track", "fartlek"]):
            return {
                "workout_type": "interval",
                "confidence": 0.9,
                "split_analysis": {},
                "lap_analysis": {},
                "segment_analysis": {},
                "classification_reason": "Strava workout + name suggests intervals"
            }
        if any(word in name for word in ["tempo", "threshold", "sustained"]):
            return {
                "workout_type": "tempo",
                "confidence": 0.9,
                "split_analysis": {},
                "lap_analysis": {},
                "segment_analysis": {},
                "classification_reason": "Strava workout + name suggests tempo"
            }
        # Strava says it's a workout but no specific name - default to "tempo"
        return {
            "workout_type": "tempo",
            "confidence": 0.85,
            "split_analysis": {},
            "lap_analysis": {},
            "segment_analysis": {},
            "classification_reason": "Strava classified as workout (defaulting to tempo)"
        }
    
    # If workout_type is 0 (not set) or None, default to "easy" run
    # This assumes anything not explicitly labeled as long run or workout is an easy run
    if strava_workout_type == 0 or strava_workout_type is None:
        # Still check name for explicit race indicators
        name = (activity.get("name") or "").lower()
        if any(word in name for word in ["race", "marathon", "half", "5k", "10k"]):
            return {
                "workout_type": "race",
                "confidence": 0.8,
                "split_analysis": {},
                "lap_analysis": {},
                "segment_analysis": {},
                "classification_reason": "Name suggests race (Strava workout_type not set)"
            }
        # Default to easy run if not explicitly a race
        return {
            "workout_type": "easy",
            "confidence": 0.7,
            "split_analysis": {},
            "lap_analysis": {},
            "segment_analysis": {},
            "classification_reason": "Strava workout_type not set - defaulting to easy run"
        }
    
    # Get split/lap data for analysis (only if Strava didn't classify it)
    splits = activity.get("splits_standard", [])
    laps = activity.get("laps", [])
    segments = activity.get("segment_efforts", [])
    
    # Analyze splits for pace variability
    split_analysis = analyze_pace_variability(splits) if splits else {}
    
    # Analyze laps for interval structure
    lap_analysis = analyze_laps(laps) if laps else {}
    
    # Analyze segments
    segment_analysis = analyze_segment_efforts(segments) if segments else {}
    
    # Combine signals
    classification_signals = []
    confidence = 0.0
    workout_type = "unknown"
    
    # High confidence: Device-recorded laps showing intervals
    if lap_analysis.get("structure") == "intervals":
        workout_type = "interval"
        classification_signals.append("interval (from device laps)")
        confidence = 0.9
    
    # High confidence: High pace variability from splits
    # BUT: High variability alone isn't enough - need to check if it's structured intervals
    # vs. just hills, traffic, or terrain changes
    elif split_analysis.get("variability") == "high":
        # Check if variability shows a pattern (alternating fast/slow = intervals)
        # vs. random variation (hills, traffic, etc.)
        pattern = split_analysis.get("pattern", "")
        if "alternating" in pattern.lower() or "repeated" in pattern.lower():
            workout_type = "interval"
            classification_signals.append("interval (structured pace variability)")
            confidence = 0.8
        else:
            # High variability but not structured - could be hills, terrain, etc.
            # Classify by average pace instead
            pace = calculate_average_pace(activity)
            if pace and goal_race_pace:
                pace_diff = abs(pace - goal_race_pace) / goal_race_pace
                if pace_diff < 0.05:
                    workout_type = "goal_pace"
                    classification_signals.append("goal pace (high variability, likely terrain)")
                    confidence = 0.6
                elif pace > goal_race_pace * 1.20:
                    workout_type = "easy"
                    classification_signals.append("easy (high variability, likely terrain)")
                    confidence = 0.6
                else:
                    workout_type = "tempo"
                    classification_signals.append("tempo (high variability, likely terrain)")
                    confidence = 0.6
            else:
                workout_type = "run"
                classification_signals.append("run (high variability, likely terrain)")
                confidence = 0.5
    
    # Medium confidence: Track segments detected
    elif segment_analysis.get("has_track"):
        workout_type = "interval"
        classification_signals.append("interval (track segments detected)")
        confidence = 0.7
    
    # Medium confidence: Low variability, steady pace
    elif split_analysis.get("variability") == "low":
        # Further classify using pace relative to goal
        pace = calculate_average_pace(activity)
        if pace and goal_race_pace:
            pace_diff = abs(pace - goal_race_pace) / goal_race_pace
            if pace_diff < 0.05:
                workout_type = "goal_pace"
                classification_signals.append("goal pace (consistent splits)")
                confidence = 0.75
            elif pace > goal_race_pace * 1.20:
                workout_type = "easy"
                classification_signals.append("easy (consistent slow pace)")
                confidence = 0.7
            else:
                workout_type = "tempo"
                classification_signals.append("tempo (consistent moderate pace)")
                confidence = 0.7
        else:
            # Use basic classification
            workout_type = classify_run_type_basic(activity, user_baselines, goal_race_pace)
            classification_signals.append(f"{workout_type} (consistent splits, basic classification)")
            confidence = 0.6
    
    # Fall back to original classification method
    if workout_type == "unknown" or not classification_signals:
        workout_type = classify_run_type_basic(activity, user_baselines, goal_race_pace)
        classification_signals.append(workout_type)
        confidence = 0.5
    
    return {
        "workout_type": workout_type,
        "confidence": confidence,
        "split_analysis": split_analysis,
        "lap_analysis": lap_analysis,
        "segment_analysis": segment_analysis,
        "classification_reason": classification_signals[0] if classification_signals else "unknown"
    }

