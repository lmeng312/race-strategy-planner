# AI Health Tracker - Trace Structure Diagram

## Arize AX / OpenInference Trace Hierarchy

```
┌─────────────────────────────────────────────────────────────────────────┐
│ ROOT TRACE: POST /api/analyze-health                                    │
│ Span Kind: SERVER                                                        │
│ Attributes:                                                              │
│   - http.method: POST                                                    │
│   - http.route: /api/analyze-health                                     │
│   - workflow.name: health_analysis                                      │
│   - workflow.type: langgraph_parallel                                   │
│   - data.workout_count: N                                               │
│   - data.recovery_count: N                                               │
│   - data.nutrition_count: N                                              │
└─────────────────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────────────┐
│ WORKFLOW SPAN: health_analysis                                          │
│ Span Kind: WORKFLOW                                                     │
│ Attributes:                                                              │
│   - workflow.name: health_analysis                                      │
│   - workflow.agents: activity,recovery,nutrition,insights               │
│   - parallel_agents: 3                                                  │
│   - session_id: <user_id>                                               │
│   - user_id: <user_id>                                                  │
│   - tags: ["health_analysis", "multi_agent", "workflow"]                │
└─────────────────────────────────────────────────────────────────────────┘
                              │
        ┌─────────────────────┼─────────────────────┐
        │                     │                     │
        ▼                     ▼                     ▼
┌──────────────────┐  ┌──────────────────┐  ┌──────────────────┐
│ ACTIVITY AGENT   │  │ RECOVERY AGENT   │  │ NUTRITION AGENT  │
│ (Parallel)       │  │ (Parallel)       │  │ (Parallel)       │
│                  │  │                  │  │                  │
│ Span Kind: AGENT │  │ Span Kind: AGENT │  │ Span Kind: AGENT │
│ Attributes:      │  │ Attributes:      │  │ Attributes:      │
│ - agent.name:    │  │ - agent.name:    │  │ - agent.name:    │
│   activity_agent  │  │   recovery_agent │  │   nutrition_agent│
│ - agent.type:    │  │ - agent.type:    │  │ - agent.type:    │
│   activity       │  │   recovery       │  │   nutrition      │
│ - agent.role:    │  │ - agent.role:    │  │ - agent.role:    │
│   performance_   │  │   readiness_     │  │   nutrition_     │
│   analyzer       │  │   calculator      │  │   analyzer       │
│ - data.workout_  │  │ - data.recovery_  │  │ - data.nutrition_│
│   count: N       │  │   count: N        │  │   count: N       │
│ - tags:          │  │ - tags:           │  │ - tags:          │
│   ["activity",   │  │   ["recovery",    │  │   ["nutrition",  │
│    "performance"]│  │    "readiness"]   │  │    "energy_      │
│                  │  │                   │  │    balance"]     │
└──────────────────┘  └──────────────────┘  └──────────────────┘
        │                     │                     │
        │                     │                     │
        ▼                     ▼                     ▼
┌──────────────────┐  ┌──────────────────┐  ┌──────────────────┐
│ PROMPT TEMPLATE  │  │ PROMPT TEMPLATE  │  │ PROMPT TEMPLATE  │
│ Span             │  │ Span             │  │ Span             │
│ - template:      │  │ - template:       │  │ - template:       │
│   activity_      │  │   recovery_       │  │   nutrition_      │
│   analysis       │  │   analysis        │  │   analysis        │
│ - version: v1.0  │  │ - version: v1.0   │  │ - version: v1.0   │
│ - variables:     │  │ - variables:      │  │ - variables:     │
│   workout_count, │  │   recovery_count, │  │   nutrition_count│
│   date_range,    │  │   sleep_avg,     │  │   avg_calories,  │
│   activity_types │  │   hrv_avg        │  │   avg_protein,   │
│                  │  │                   │  │   avg_carbs      │
└──────────────────┘  └──────────────────┘  └──────────────────┘
        │                     │                     │
        ▼                     ▼                     ▼
┌──────────────────┐  ┌──────────────────┐  ┌──────────────────┐
│ LLM CALL         │  │ LLM CALL         │  │ LLM CALL         │
│ (ChatOpenAI)     │  │ (ChatOpenAI)      │  │ (ChatOpenAI)     │
│                  │  │                  │  │                  │
│ Span Kind: LLM   │  │ Span Kind: LLM   │  │ Span Kind: LLM   │
│ Attributes:      │  │ Attributes:      │  │ Attributes:      │
│ - llm.model:     │  │ - llm.model:     │  │ - llm.model:     │
│   gpt-4o-mini    │  │   gpt-4o-mini     │  │   gpt-4o-mini    │
│ - llm.input:     │  │ - llm.input:     │  │ - llm.input:     │
│   <prompt>       │  │   <prompt>       │  │   <prompt>       │
│ - llm.output:    │  │ - llm.output:    │  │ - llm.output:    │
│   <response>     │  │   <response>     │  │   <response>     │
│ - llm.token_     │  │ - llm.token_     │  │ - llm.token_     │
│   count: N       │  │   count: N       │  │   count: N       │
└──────────────────┘  └──────────────────┘  └──────────────────┘
        │                     │                     │
        ▼                     ▼                     │
┌──────────────────┐  ┌──────────────────┐         │
│ TOOL CALL        │  │ TOOL CALL        │         │
│ analyze_         │  │ calculate_       │         │
│ performance_     │  │ readiness_score  │         │
│ trends           │  │                  │         │
│                  │  │                  │         │
│ Span Kind: TOOL  │  │ Span Kind: TOOL  │         │
│ Attributes:      │  │ Attributes:      │         │
│ - tool.name:     │  │ - tool.name:     │         │
│   analyze_       │  │   calculate_     │         │
│   performance_   │  │   readiness_     │         │
│   trends         │  │   score          │         │
│ - tool.input:    │  │ - tool.input:    │         │
│   <args>         │  │   <args>         │         │
│ - tool.output:   │  │ - tool.output:   │         │
│   <result>       │  │   <result>       │         │
└──────────────────┘  └──────────────────┘         │
        │                     │                     │
        └─────────────────────┴─────────────────────┘
                              │
                              ▼
                    ┌──────────────────┐
                    │ INSIGHTS AGENT   │
                    │ (Sequential)     │
                    │                  │
                    │ Span Kind: AGENT │
                    │ Attributes:     │
                    │ - agent.name:    │
                    │   insights_agent │
                    │ - agent.type:    │
                    │   insights       │
                    │ - agent.role:    │
                    │   synthesizer    │
                    │ - tags:          │
                    │   ["insights",   │
                    │    "synthesis",  │
                    │    "final"]      │
                    └──────────────────┘
                              │
                              ▼
                    ┌──────────────────┐
                    │ PROMPT TEMPLATE  │
                    │ Span             │
                    │ - template:      │
                    │   insights_      │
                    │   synthesis      │
                    │ - version: v1.0  │
                    │ - variables:     │
                    │   activity_      │
                    │   analysis,      │
                    │   recovery_      │
                    │   analysis,      │
                    │   nutrition_     │
                    │   analysis       │
                    └──────────────────┘
                              │
                              ▼
                    ┌──────────────────┐
                    │ LLM CALL         │
                    │ (ChatOpenAI)     │
                    │                  │
                    │ Span Kind: LLM   │
                    │ Attributes:      │
                    │ - llm.model:     │
                    │   gpt-4o-mini    │
                    │ - llm.input:     │
                    │   <synthesis     │
                    │    prompt>       │
                    │ - llm.output:    │
                    │   <final         │
                    │    insights>     │
                    └──────────────────┘
                              │
                              ▼
                    ┌──────────────────┐
                    │ TOOL CALL        │
                    │ detect_          │
                    │ correlations     │
                    │ (if not lite     │
                    │  mode)           │
                    │                  │
                    │ Span Kind: TOOL  │
                    │ Attributes:      │
                    │ - tool.name:     │
                    │   detect_        │
                    │   correlations   │
                    │ - tool.input:    │
                    │   <data>         │
                    │ - tool.output:   │
                    │   <correlations> │
                    └──────────────────┘
                              │
                              ▼
                    ┌──────────────────┐
                    │ END TRACE        │
                    └──────────────────┘

## Trace Flow Summary

1. **Root Trace**: FastAPI endpoint `/api/analyze-health` receives request
2. **Workflow Span**: Wraps entire multi-agent execution with metadata
3. **Parallel Execution** (simultaneous):
   - Activity Agent → LLM Call → Tool Call (analyze_performance_trends)
   - Recovery Agent → LLM Call → Tool Call (calculate_readiness_score)
   - Nutrition Agent → LLM Call (no tools)
4. **Sequential Execution** (after parallel agents complete):
   - Insights Agent → LLM Call → Tool Call (detect_correlations, if enabled)
5. **Response**: All spans complete, trace sent to Arize AX

## Span Attributes by Agent

### Activity Agent
- `agent.name`: "activity_agent"
- `agent.type`: "activity"
- `agent.role`: "performance_analyzer"
- `data.workout_count`: Number of workouts analyzed
- `data.activity_types`: List of activity types

### Recovery Agent
- `agent.name`: "recovery_agent"
- `agent.type`: "recovery"
- `agent.role`: "readiness_calculator"
- `data.recovery_count`: Number of recovery data points
- `data.sleep_avg`: Average sleep hours
- `data.hrv_avg`: Average HRV in ms

### Nutrition Agent
- `agent.name`: "nutrition_agent"
- `agent.type`: "nutrition"
- `agent.role`: "nutrition_analyzer"
- `data.nutrition_count`: Number of nutrition entries
- `data.avg_calories`: Average daily calories
- `data.avg_protein`: Average protein intake

### Insights Agent
- `agent.name`: "insights_agent"
- `agent.type`: "insights"
- `agent.role`: "synthesizer"
- Combines outputs from all three parallel agents

## Observability Features

- **Auto-instrumentation**: LangChain and LiteLLM calls automatically traced
- **Manual attributes**: Custom span attributes for agent metadata
- **Prompt tracking**: Prompt templates tracked with versions
- **Tool tracking**: All tool calls instrumented
- **Error tracking**: Exceptions recorded in spans
- **Session tracking**: User and session IDs propagated through traces

