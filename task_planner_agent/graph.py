import sys

# Force standard streams to use UTF-8 to prevent CP1252/ASCII encoding crashes on Windows
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8")

from langgraph.graph import StateGraph, START, END
from task_planner_agent.state import PlannerState
from task_planner_agent.nodes import (
    analyze_goal,
    generate_tasks,
    summarize_tasks,
    prioritize_tasks,
    create_schedule,
    generate_final_plan
)

def route_after_generation(state: PlannerState) -> str:
    """
    Conditional routing function.
    Checks the number of tasks generated:
    - If > 15: routes to the 'summarize_tasks' node to reduce the list.
    - Otherwise: bypasses summarization and goes directly to 'prioritize_tasks'.
    """
    tasks = state.get("tasks", [])
    if len(tasks) > 15:
        print(f"--- ROUTING: Task list size is {len(tasks)} (> 15). Routing to 'summarize_tasks' ---")
        return "summarize"
    else:
        print(f"--- ROUTING: Task list size is {len(tasks)} (<= 15). Routing directly to 'prioritize_tasks' ---")
        return "continue"

# Initialize the state graph with our schema
workflow = StateGraph(PlannerState)

# Register all nodes
workflow.add_node("analyze_goal", analyze_goal)
workflow.add_node("generate_tasks", generate_tasks)
workflow.add_node("summarize_tasks", summarize_tasks) # Displays as "Summarize Tasks"
workflow.add_node("prioritize_tasks", prioritize_tasks)
workflow.add_node("create_schedule", create_schedule)
workflow.add_node("generate_final_plan", generate_final_plan)

# Add connections (edges)
workflow.add_edge(START, "analyze_goal")
workflow.add_edge("analyze_goal", "generate_tasks")

# Add the conditional edge after generating tasks
workflow.add_conditional_edges(
    "generate_tasks",
    route_after_generation,
    {
        "summarize": "summarize_tasks",
        "continue": "prioritize_tasks"
    }
)

# Add sequential edges for the rest of the flow
workflow.add_edge("summarize_tasks", "prioritize_tasks")
workflow.add_edge("prioritize_tasks", "create_schedule")
workflow.add_edge("create_schedule", "generate_final_plan")
workflow.add_edge("generate_final_plan", END)

# Compile the graph
planner_graph = workflow.compile()
