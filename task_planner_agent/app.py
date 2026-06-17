import streamlit as st
import os
import sys

# Force standard streams to use UTF-8 to prevent CP1252/ASCII encoding crashes on Windows
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8")

from typing import Dict, Any

# Ensure parent directory is in Python path for absolute imports
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from dotenv import load_dotenv
load_dotenv() # Load environment variables from a .env file if present

from task_planner_agent.graph import planner_graph

# Configure Streamlit page layout and theme
st.set_page_config(
    page_title="AI Task Planner Agent",
    page_icon="📅",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Premium UI Header and Custom CSS Styling
st.markdown("""
    <style>
    .main-title {
        font-family: 'Outfit', 'Inter', sans-serif;
        font-weight: 800;
        font-size: 3rem;
        background: linear-gradient(135deg, #6366f1, #3b82f6, #ec4899);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-bottom: 0.5rem;
    }
    .subtitle {
        font-family: 'Inter', sans-serif;
        font-size: 1.1rem;
        color: #64748b;
        margin-bottom: 2rem;
    }
    .card {
        border-radius: 12px;
        padding: 1.5rem;
        background-color: #0f172a;
        border: 1px solid #1e293b;
        margin-bottom: 1rem;
    }
    .badge-high {
        background-color: #ef4444;
        color: white;
        padding: 0.2rem 0.5rem;
        border-radius: 4px;
        font-weight: bold;
        font-size: 0.8rem;
    }
    .badge-medium {
        background-color: #f59e0b;
        color: white;
        padding: 0.2rem 0.5rem;
        border-radius: 4px;
        font-weight: bold;
        font-size: 0.8rem;
    }
    .badge-low {
        background-color: #10b981;
        color: white;
        padding: 0.2rem 0.5rem;
        border-radius: 4px;
        font-weight: bold;
        font-size: 0.8rem;
    }
    </style>
""", unsafe_allow_html=True)

# ----------------- Sidebar Configuration -----------------
with st.sidebar:
    st.markdown("## ⚙️ Configuration")
    
    # Check if API Key is already present in environment variables
    env_key = os.getenv("OPENAI_API_KEY")
    key_loaded = False
    
    if env_key:
        st.success("✅ OpenAI API Key loaded from environment variable (.env)")
        key_loaded = True
        
    api_key_input = st.text_input(
        "OpenAI API Key (Override/Set)",
        type="password",
        placeholder="sk-...",
        help="Paste your OpenAI API key here. If set in environment, you can leave this blank."
    )
    
    if api_key_input:
        os.environ["OPENAI_API_KEY"] = api_key_input
        st.success("🔑 Custom API Key set for current session!")
        key_loaded = True
        
    st.markdown("---")
    st.markdown("### About the App")
    st.info(
        "This Task Planner app uses a multi-step **LangGraph** workflow. "
        "It showcases nodes, state variables, edges, and conditional routing logic. "
        "If you request more than 15 tasks, the agent routes to a special 'Summarize Tasks' "
        "node to prune the list."
    )

# ----------------- Main UI -----------------
st.markdown("<h1 class='main-title'>📅 AI-Powered Task Planner</h1>", unsafe_allow_html=True)
st.markdown("<p class='subtitle'>Orchestrating structural study and task plans with LangGraph and OpenAI</p>", unsafe_allow_html=True)

# Graph representation code generator
def render_workflow_graph(current_step: str = None, has_summarized: bool = False):
    """
    Renders the Mermaid flowchart, dynamically highlighting completed or active paths.
    """
    # Base mermaid flowchart
    mermaid_code = """
    flowchart TD
        START([Start]) --> AG[Analyze Goal]
        AG --> GT[Generate Tasks]
        GT --> COND{Tasks > 15?}
        COND -- Yes --> ST[Summarize Tasks]
        COND -- No --> PT[Prioritize Tasks]
        ST --> PT
        PT --> CS[Create Schedule]
        CS --> GFP[Generate Final Plan]
        GFP --> END([End])

        %% Styles
        classDef default fill:#1e293b,stroke:#334155,stroke-width:2px,color:#f8fafc;
        classDef startEnd fill:#0f766e,stroke:#14b8a6,stroke-width:2px,color:#ffffff;
        classDef cond fill:#b45309,stroke:#f59e0b,stroke-width:2px,color:#ffffff;
        classDef completed fill:#1d4ed8,stroke:#3b82f6,stroke-width:2px,color:#ffffff;
        classDef active fill:#ec4899,stroke:#f472b6,stroke-width:2px,color:#ffffff;

        class START,END startEnd;
        class COND cond;
    """
    
    # Apply highlight classes based on current state
    if current_step:
        steps = ["analyze_goal", "generate_tasks", "summarize_tasks", "prioritize_tasks", "create_schedule", "generate_final_plan"]
        try:
            current_idx = steps.index(current_step)
            completed_steps = steps[:current_idx]
            
            # Map state step keys to Mermaid nodes
            node_map = {
                "analyze_goal": "AG",
                "generate_tasks": "GT",
                "summarize_tasks": "ST",
                "prioritize_tasks": "PT",
                "create_schedule": "CS",
                "generate_final_plan": "GFP"
            }
            
            completed_nodes = [node_map[s] for s in completed_steps if s in node_map]
            
            # Remove summarize node from completed nodes if we skipped it
            if not has_summarized and "ST" in completed_nodes:
                completed_nodes.remove("ST")
                
            active_node = node_map.get(current_step)
            
            if completed_nodes:
                mermaid_code += f"\n        class {','.join(completed_nodes)} completed;"
            if active_node:
                # If skipping summarize tasks, make sure we show we bypassed it
                if current_step == "prioritize_tasks" and not has_summarized:
                    mermaid_code += f"\n        class {active_node} active;"
                else:
                    mermaid_code += f"\n        class {active_node} active;"
        except ValueError:
            pass
            
    # If workflow is complete
    elif st.session_state.get("execution_complete", False):
        nodes = ["AG", "GT", "PT", "CS", "GFP"]
        if st.session_state.get("summarized_tasks_run", False):
            nodes.append("ST")
        mermaid_code += f"\n        class {','.join(nodes)} completed;"
        
    st.markdown(f"```mermaid\n{mermaid_code}\n```")

# Define columns layout: Left side for inputs/workflow graph, Right side for planning results
col_left, col_right = st.columns([2, 3])

with col_left:
    st.markdown("### ✍️ Define Your Goal")
    user_goal = st.text_input(
        "What do you want to accomplish?",
        value="I have a DSA exam in 5 days",
        help="Type any learning goal or project timeline. Try a large timeline/goal to trigger task summarization!"
    )
    
    st.markdown("#### Try these examples:")
    col_ex1, col_ex2 = st.columns(2)
    if col_ex1.button("Learn React in 7 days"):
        user_goal = "Learn React in 7 days"
        st.rerun()
    if col_ex2.button("Master Full Stack in 3 days (triggers prune)"):
        user_goal = "Master full stack web development including frontend, backend, databases, DevOps, testing, security, and cloud architectures in 3 days"
        st.rerun()
        
    generate_btn = st.button("🚀 Generate Structured Plan", use_container_width=True)
    
    st.markdown("---")
    st.markdown("### 🔄 LangGraph Workflow Graph")
    
    # Render static or active graph state
    if "current_step" in st.session_state:
        render_workflow_graph(st.session_state["current_step"], st.session_state.get("summarized_tasks_run", False))
    else:
        render_workflow_graph()

with col_right:
    st.markdown("### 📋 Generated Task Plan")
    
    if generate_btn:
        if not key_loaded:
            st.error("⚠️ OpenAI API Key is missing. Please set your OpenAI API key in the sidebar configuration.")
        else:
            # Clear previous execution state
            st.session_state["goal_analysis"] = None
            st.session_state["initial_tasks"] = None
            st.session_state["summarized_tasks"] = None
            st.session_state["summarized_tasks_run"] = False
            st.session_state["priorities"] = None
            st.session_state["schedule"] = None
            st.session_state["final_plan"] = None
            st.session_state["execution_complete"] = False
            st.session_state["current_step"] = "analyze_goal"
            
            # Run workflow and stream outputs
            with st.status("🚀 Running LangGraph Workflow...", expanded=True) as status_container:
                try:
                    # Inputs for the graph
                    inputs = {"goal": user_goal}
                    
                    # Stream steps
                    for output in planner_graph.stream(inputs, stream_mode="updates"):
                        for node_name, state_update in output.items():
                            st.session_state["current_step"] = node_name
                            
                            if node_name == "analyze_goal":
                                status_container.update(label="🔍 Analyzing Goal...", state="running")
                                st.write("✅ Analyzed user goal & objectives.")
                                st.session_state["goal_analysis"] = state_update.get("analysis", {})
                                
                            elif node_name == "generate_tasks":
                                status_container.update(label="📝 Generating Task Breakdown...", state="running")
                                st.write("✅ Generated initial task list.")
                                st.session_state["initial_tasks"] = state_update.get("tasks", [])
                                
                            elif node_name == "summarize_tasks":
                                status_container.update(label="✂️ Reducing Task list...", state="running")
                                st.write("✅ Condensed task list to fit timeline (tasks > 15).")
                                st.session_state["summarized_tasks"] = state_update.get("tasks", [])
                                st.session_state["summarized_tasks_run"] = True
                                
                            elif node_name == "prioritize_tasks":
                                status_container.update(label="⚡ Prioritizing Tasks...", state="running")
                                st.write("✅ Prioritized tasks (High/Medium/Low).")
                                st.session_state["priorities"] = state_update.get("prioritized_tasks", [])
                                
                            elif node_name == "create_schedule":
                                status_container.update(label="📅 Crafting Day-wise Schedule...", state="running")
                                st.write("✅ Created study/action schedule.")
                                st.session_state["schedule"] = state_update.get("schedule", "")
                                
                            elif node_name == "generate_final_plan":
                                status_container.update(label="✍️ Formulating Final Action Plan...", state="running")
                                st.write("✅ Compiled comprehensive final plan.")
                                st.session_state["final_plan"] = state_update.get("final_plan", "")
                    
                    # Execution finishes
                    st.session_state["execution_complete"] = True
                    status_container.update(label="✨ Goal Planning Complete!", state="complete")
                    if "current_step" in st.session_state:
                        del st.session_state["current_step"]
                        
                except Exception as e:
                    status_container.update(label="❌ Planning Failed", state="error")
                    st.error(f"Error executing workflow: {str(e)}")
                    
            if st.session_state.get("execution_complete", False):
                st.rerun()
                
    # ----------------- Display Outputs in Expanders -----------------
    
    # 1. Goal Analysis
    with st.expander("🔍 1. Goal Analysis", expanded=st.session_state.get("execution_complete", False)):
        analysis = st.session_state.get("goal_analysis")
        if analysis:
            st.markdown(f"**Topic:** {analysis.get('topic', 'N/A')}")
            st.markdown(f"**Timeline:** {analysis.get('timeline', 'N/A')}")
            st.markdown(f"**Key Objective:** {analysis.get('key_objective', 'N/A')}")
        else:
            st.info("Run the workflow to see Goal Analysis results.")
            
    # 2. Generated Tasks
    with st.expander("📝 2. Generated Tasks", expanded=False):
        initial = st.session_state.get("initial_tasks")
        summarized = st.session_state.get("summarized_tasks")
        summarized_run = st.session_state.get("summarized_tasks_run", False)
        
        if initial:
            if summarized_run:
                st.warning(f"⚠️ Initial breakdown generated **{len(initial)}** tasks, which exceeded the limit of 15.")
                st.markdown("#### Pruned & Summarized Task List:")
                for i, t in enumerate(summarized, 1):
                    st.markdown(f"{i}. {t}")
                st.markdown("---")
                st.markdown("#### Original Task List:")
                for i, t in enumerate(initial, 1):
                    st.markdown(f"<del>{i}. {t}</del>", unsafe_allow_html=True)
            else:
                st.success(f"Generated **{len(initial)}** tasks (within the limit of 15). Summarize node was bypassed.")
                for i, t in enumerate(initial, 1):
                    st.markdown(f"{i}. {t}")
        else:
            st.info("Run the workflow to see generated tasks.")
            
    # 3. Prioritized Tasks
    with st.expander("⚡ 3. Prioritized Tasks", expanded=False):
        priorities = st.session_state.get("priorities")
        if priorities:
            # Build list with badges
            for item in priorities:
                task_name = item.get("task", "")
                priority_val = item.get("priority", "Medium").capitalize()
                
                badge_class = "badge-medium"
                if priority_val == "High":
                    badge_class = "badge-high"
                elif priority_val == "Low":
                    badge_class = "badge-low"
                    
                st.markdown(
                    f"<div style='display: flex; justify-content: space-between; align-items: center; margin-bottom: 0.5rem;'>"
                    f"<span>🔹 {task_name}</span>"
                    f"<span class='{badge_class}'>{priority_val}</span>"
                    f"</div>",
                    unsafe_allow_html=True
                )
        else:
            st.info("Run the workflow to see prioritized tasks.")
            
    # 4. Day-wise Schedule
    with st.expander("📅 4. Day-wise Schedule", expanded=False):
        schedule = st.session_state.get("schedule")
        if schedule:
            st.markdown(schedule)
        else:
            st.info("Run the workflow to see the schedule.")
            
    # 5. Final Plan
    with st.expander("✨ 5. Final Plan", expanded=st.session_state.get("execution_complete", False)):
        final_plan = st.session_state.get("final_plan")
        if final_plan:
            st.markdown(final_plan)
            st.download_button(
                label="📥 Download Study Plan (Markdown)",
                data=final_plan,
                file_name="study_plan.md",
                mime="text/markdown"
            )
        else:
            st.info("Run the workflow to generate the final study plan.")
