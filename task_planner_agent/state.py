from typing import TypedDict, List, Dict, Any

class PlannerState(TypedDict):
    """
    Represents the shared state of the task planning workflow.
    """
    goal: str                     # The user's input goal
    analysis: Dict[str, Any]      # Extracted information (topic, timeline, key objective)
    tasks: List[str]              # List of generated task names
    prioritized_tasks: List[Dict[str, Any]] # List of tasks with assigned priorities (High/Medium/Low)
    schedule: str                 # The generated day-wise schedule
    final_plan: str               # The consolidated final study/action plan
