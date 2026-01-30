"""
Test script for Race Strategy Planner backend
Tests the multi-agent system with sample data
"""

import json
from datetime import date, timedelta
from race_strategy_main import (
    RaceStrategyRequest,
    WorkoutData,
    RecoveryData,
    NutritionEntry,
    NutritionEstimateRequest,
    estimate_nutrition_from_description,
    calculate_readiness_score,
    analyze_performance_trends,
    build_race_strategy_graph
)


def test_nutrition_estimator():
    """Test AI nutrition estimator"""
    print("\n" + "="*60)
    print("TEST 1: AI Nutrition Estimator")
    print("="*60)
    
    description = "Oatmeal with banana for breakfast, chicken wrap with veggies for lunch, salmon with rice and broccoli for dinner, protein bar as snack"
    
    result = estimate_nutrition_from_description.invoke({"meal_description": description})
    
    print(f"\nMeal Description:")
    print(f"  {description}")
    print(f"\nEstimated Nutrition:")
    print(f"  Calories: {result['calories']} kcal")
    print(f"  Protein: {result['protein_g']}g")
    print(f"  Carbs: {result['carbs_g']}g")
    print(f"  Fat: {result['fat_g']}g")
    print(f"  Confidence: {result['confidence_score']:.2f}")
    
    assert result['calories'] > 0, "Calories should be positive"
    print("\n✓ Nutrition estimator test passed!")


def test_readiness_calculator():
    """Test readiness score calculation"""
    print("\n" + "="*60)
    print("TEST 2: Readiness Score Calculator")
    print("="*60)
    
    result = calculate_readiness_score.invoke({
        "sleep_hours": 7.8,
        "hrv_ms": 62,
        "rhr_bpm": 48,
        "training_load": "moderate",
        "days_since_rest": 3
    })
    
    print(f"\nInput Metrics:")
    print(f"  Sleep: 7.8h")
    print(f"  HRV: 62ms")
    print(f"  RHR: 48bpm")
    print(f"  Training Load: moderate")
    print(f"  Days Since Rest: 3")
    
    print(f"\nReadiness Score: {result['readiness_score']}/10")
    print(f"Recommendation: {result['recommendation']}")
    print(f"\nFactors:")
    for factor in result['factors']:
        print(f"  - {factor}")
    
    assert 1 <= result['readiness_score'] <= 10, "Score should be 1-10"
    print("\n✓ Readiness calculator test passed!")


def test_performance_trends():
    """Test performance trend analysis"""
    print("\n" + "="*60)
    print("TEST 3: Performance Trend Analysis")
    print("="*60)
    
    # Create sample workout data (showing improvement)
    today = date.today()
    workouts = [
        {"date": str(today - timedelta(days=90)), "activity_type": "running", "avg_pace_min_per_km": 6.5},
        {"date": str(today - timedelta(days=80)), "activity_type": "running", "avg_pace_min_per_km": 6.3},
        {"date": str(today - timedelta(days=70)), "activity_type": "running", "avg_pace_min_per_km": 6.2},
        {"date": str(today - timedelta(days=60)), "activity_type": "running", "avg_pace_min_per_km": 6.0},
        {"date": str(today - timedelta(days=50)), "activity_type": "running", "avg_pace_min_per_km": 5.9},
        {"date": str(today - timedelta(days=40)), "activity_type": "running", "avg_pace_min_per_km": 5.75},
        {"date": str(today - timedelta(days=30)), "activity_type": "running", "avg_pace_min_per_km": 5.7},
        {"date": str(today - timedelta(days=20)), "activity_type": "running", "avg_pace_min_per_km": 5.6},
        {"date": str(today - timedelta(days=10)), "activity_type": "running", "avg_pace_min_per_km": 5.5},
        {"date": str(today - timedelta(days=5)), "activity_type": "running", "avg_pace_min_per_km": 5.4},
    ]
    
    result = analyze_performance_trends.invoke({
        "workouts": workouts,
        "metric": "pace"
    })
    
    print(f"\nWorkout Data:")
    print(f"  {len(workouts)} running workouts")
    print(f"  Period: {result['date_range']}")
    
    print(f"\nPerformance Analysis:")
    print(f"  Trend: {result['trend']}")
    print(f"  Starting Pace: {result['starting_value']} min/km")
    print(f"  Current Pace: {result['current_value']} min/km")
    print(f"  Best Pace: {result['best_value']} min/km")
    print(f"  Improvement: {result['improvement_percentage']}%")
    
    assert result['trend'] == 'improving', "Pace should be improving"
    print("\n✓ Performance trends test passed!")


def test_multi_agent_workflow():
    """Test complete multi-agent race strategy analysis"""
    print("\n" + "="*60)
    print("TEST 4: Multi-Agent Race Strategy Analysis (Full Workflow)")
    print("="*60)
    
    # Prepare sample data
    today = date.today()
    
    # Sample workouts (last 30 days)
    workouts = []
    for i in range(30, 0, -3):
        workouts.append(WorkoutData(
            date=today - timedelta(days=i),
            activity_type="running",
            duration_min=30,
            distance_km=5.0,
            avg_pace_min_per_km=5.5 + (i * 0.02),  # Improving over time
            avg_hr_bpm=150
        ).dict())
    
    # Sample recovery data
    recovery = []
    for i in range(30, 0, -1):
        recovery.append(RecoveryData(
            date=today - timedelta(days=i),
            sleep_hours=7.5 + (0.1 * (i % 3)),  # Varies slightly
            hrv_ms=60 + (i % 10),
            rhr_bpm=48
        ).dict())
    
    # Sample nutrition
    nutrition = []
    for i in range(15, 0, -1):
        nutrition.append(NutritionEntry(
            date=today - timedelta(days=i),
            calories=2200,
            protein_g=120,
            carbs_g=280,
            fat_g=70,
            method="manual"
        ).dict())
    
    # Create request
    request = RaceStrategyRequest(
        workouts=workouts,
        recovery=recovery,
        nutrition=nutrition
    )
    
    print(f"\nInput Data:")
    print(f"  Workouts: {len(workouts)} runs over 30 days")
    print(f"  Recovery: {len(recovery)} days of sleep/HRV data")
    print(f"  Nutrition: {len(nutrition)} days logged")
    
    # Build and run graph
    print(f"\nRunning Multi-Agent Analysis...")
    print(f"  → Training Progress Agent (analyzing workouts)")
    print(f"  → Recovery Agent (calculating readiness)")
    print(f"  → Nutrition Agent (analyzing diet)")
    print(f"  → Race Strategy Agent (synthesizing findings)")
    
    graph = build_race_strategy_graph()
    
    state = {
        "messages": [],
        "race_strategy_request": request.dict(),
        "tool_calls": []
    }
    
    result = graph.invoke(state)
    
    print(f"\n" + "="*60)
    print("RESULTS:")
    print("="*60)
    
    print(f"\n📊 ACTIVITY ANALYSIS:")
    print(f"{result.get('activity_analysis', 'N/A')[:300]}...")
    
    print(f"\n💤 RECOVERY ANALYSIS:")
    print(f"{result.get('recovery_analysis', 'N/A')[:300]}...")
    
    print(f"\n🍽️ NUTRITION ANALYSIS:")
    print(f"{result.get('nutrition_analysis', 'N/A')[:300]}...")
    
    print(f"\n💡 INSIGHTS:")
    print(f"{result.get('final_insights', 'N/A')[:300]}...")
    
    print(f"\n🎯 READINESS SCORE: {result.get('readiness_score', 'N/A')}/10")
    
    print(f"\n🔧 Tool Calls:")
    for call in result.get('tool_calls', []):
        print(f"  - {call['agent']}: {call['tool']}")
    
    assert result.get('activity_analysis'), "Should have activity analysis"
    assert result.get('recovery_analysis'), "Should have recovery analysis"
    assert result.get('nutrition_analysis'), "Should have nutrition analysis"
    assert result.get('final_insights'), "Should have final insights"
    
    print("\n✓ Multi-agent workflow test passed!")


def main():
    """Run all tests"""
    print("\n" + "="*60)
    print("AI HEALTH TRACKER - BACKEND TEST SUITE")
    print("="*60)
    
    try:
        test_nutrition_estimator()
        test_readiness_calculator()
        test_performance_trends()
        test_multi_agent_workflow()
        
        print("\n" + "="*60)
        print("✓ ALL TESTS PASSED!")
        print("="*60)
        print("\nThe Race Strategy Planner backend is working correctly!")
        print("\nNext steps:")
        print("  1. Run the server: python race_strategy_main.py")
        print("  2. Test API: curl http://localhost:8001/health")
        print("  3. Try nutrition estimate: POST /api/nutrition/estimate")
        print("  4. Run full analysis: POST /api/analyze-race-strategy")
        
    except Exception as e:
        print(f"\n✗ TEST FAILED: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()


