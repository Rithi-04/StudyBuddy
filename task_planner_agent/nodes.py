import json
import re
import sys

# Force standard streams to use UTF-8 to prevent CP1252/ASCII encoding crashes on Windows
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8")

from typing import Dict, Any, List
from langchain_openai import ChatOpenAI
from langchain_core.messages import SystemMessage, HumanMessage
from task_planner_agent.state import PlannerState
from task_planner_agent.prompts import (
    ANALYZE_GOAL_PROMPT,
    GENERATE_TASKS_PROMPT,
    SUMMARIZE_TASKS_PROMPT,
    PRIORITIZE_TASKS_PROMPT,
    CREATE_SCHEDULE_PROMPT,
    GENERATE_PLAN_PROMPT
)

def get_llm() -> ChatOpenAI:
    """
    Initializes and returns the ChatOpenAI language model.
    It automatically reads from the environment variables.
    """
    return ChatOpenAI(model="gpt-4o-mini", temperature=0.5)

def parse_json_response(content: str) -> Any:
    """
    Helper function to robustly clean and parse JSON response from the LLM,
    handling markdown blocks (like ```json ... ```) and minor formatting errors.
    """
    cleaned = content.strip()
    
    # Strip markdown code formatting if present
    if cleaned.startswith("```"):
        match = re.search(r"^```(?:json)?\s*(.*?)\s*```$", cleaned, re.DOTALL | re.IGNORECASE)
        if match:
            cleaned = match.group(1).strip()
            
    try:
        return json.loads(cleaned)
    except json.JSONDecodeError as e:
        # Fallback: Find first [ or { and last ] or }
        try:
            start_idx = min(cleaned.find("[") if "[" in cleaned else len(cleaned), 
                            cleaned.find("{") if "{" in cleaned else len(cleaned))
            end_idx = max(cleaned.rfind("]") if "]" in cleaned else -1, 
                          cleaned.rfind("}") if "}" in cleaned else -1)
            if start_idx < len(cleaned) and end_idx != -1 and start_idx < end_idx:
                return json.loads(cleaned[start_idx:end_idx+1])
        except Exception:
            pass
        raise ValueError(f"Could not parse LLM output as JSON: {content}") from e

def analyze_goal(state: PlannerState) -> Dict[str, Any]:
    """
    Analyzes the user's goal to extract:
    - Goal topic
    - Timeline
    - Key objective
    """
    print("--- NODE: Analyze Goal ---")
    llm = get_llm()
    prompt = ANALYZE_GOAL_PROMPT.format(goal=state["goal"])
    
    response = llm.invoke([HumanMessage(content=prompt)])
    analysis = parse_json_response(response.content)
    
    return {"analysis": analysis}

def generate_tasks(state: PlannerState) -> Dict[str, Any]:
    """
    Breaks down the analyzed goal into a series of actionable, sequential tasks.
    """
    print("--- NODE: Generate Tasks ---")
    llm = get_llm()
    analysis = state["analysis"]
    prompt = GENERATE_TASKS_PROMPT.format(
        topic=analysis.get("topic", "N/A"),
        timeline=analysis.get("timeline", "N/A"),
        key_objective=analysis.get("key_objective", "N/A")
    )
    
    response = llm.invoke([HumanMessage(content=prompt)])
    tasks = parse_json_response(response.content)
    
    # Ensure it's a list
    if not isinstance(tasks, list):
        tasks = [tasks] if tasks else []
        
    return {"tasks": tasks}

def summarize_tasks(state: PlannerState) -> Dict[str, Any]:
    """
    [Conditional Edge Target] Summarizes and consolidates the task list 
    if the number of tasks exceeds 15.
    """
    print("--- NODE: Summarize Tasks ---")
    llm = get_llm()
    tasks_list = state["tasks"]
    prompt = SUMMARIZE_TASKS_PROMPT.format(
        count=len(tasks_list),
        tasks=json.dumps(tasks_list)
    )
    
    response = llm.invoke([HumanMessage(content=prompt)])
    reduced_tasks = parse_json_response(response.content)
    
    if not isinstance(reduced_tasks, list):
        reduced_tasks = [reduced_tasks] if reduced_tasks else []
        
    return {"tasks": reduced_tasks}

def prioritize_tasks(state: PlannerState) -> Dict[str, Any]:
    """
    Assigns a priority (High, Medium, Low) to each task.
    """
    print("--- NODE: Prioritize Tasks ---")
    llm = get_llm()
    analysis = state["analysis"]
    tasks_list = state["tasks"]
    
    prompt = PRIORITIZE_TASKS_PROMPT.format(
        key_objective=analysis.get("key_objective", "N/A"),
        tasks=json.dumps(tasks_list)
    )
    
    response = llm.invoke([HumanMessage(content=prompt)])
    prioritized = parse_json_response(response.content)
    
    if not isinstance(prioritized, list):
        prioritized = []
        
    return {"prioritized_tasks": prioritized}

def create_schedule(state: PlannerState) -> Dict[str, Any]:
    """
    Generates a day-wise schedule based on the timeline and prioritized tasks.
    """
    print("--- NODE: Create Schedule ---")
    llm = get_llm()
    analysis = state["analysis"]
    prioritized = state["prioritized_tasks"]
    
    prompt = CREATE_SCHEDULE_PROMPT.format(
        timeline=analysis.get("timeline", "N/A"),
        prioritized_tasks=json.dumps(prioritized)
    )
    
    response = llm.invoke([HumanMessage(content=prompt)])
    return {"schedule": response.content.strip()}

def generate_final_plan(state: PlannerState) -> Dict[str, Any]:
    """
    Synthesizes the goal analysis, task list, priorities, and schedule 
    into a cohesive, human-readable plan.
    """
    print("--- NODE: Generate Final Plan ---")
    llm = get_llm()
    
    prompt = GENERATE_PLAN_PROMPT.format(
        goal=state["goal"],
        analysis=json.dumps(state["analysis"]),
        prioritized_tasks=json.dumps(state["prioritized_tasks"]),
        schedule=state["schedule"]
    )
    
    response = llm.invoke([HumanMessage(content=prompt)])
    return {"final_plan": response.content.strip()}
