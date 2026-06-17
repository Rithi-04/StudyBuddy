# AI-Powered Task Planner Web Application (LangGraph & Streamlit)

This repository implements a simple AI-powered Task Planner web application designed as a learning project for understanding **LangGraph** concepts.

The application accepts a user's goal (e.g., *"I have a DSA exam in 5 days"*) and automatically runs a multi-step LangGraph workflow to generate an organized day-wise action plan.

## 🚀 Key Features Demonstrated
- **LangGraph State Management:** A shared `PlannerState` dictionary passed between nodes.
- **Sequential Nodes:** Extracting goal objectives, generating tasks, prioritizing them, building schedules, and creating a final plan.
- **Conditional Routing Edge:** If the generated task breakdown produces more than 15 tasks, the graph conditionally routes to a **"Summarize Tasks"** node to trim and consolidate the list before proceeding to scheduling.
- **Streamlit Dynamic UI:** Real-time updates during graph execution, interactive tabs/expanders, and dynamic visualization of the LangGraph workflow utilizing Mermaid diagrams.

---

## 🛠️ Tech Stack
- **Python 3.10+**
- **LangGraph** (StateGraph framework)
- **LangChain** (Orchestrating messages)
- **OpenAI API** (Using `gpt-4o-mini` for fast and cost-effective planning)
- **Streamlit** (Clean, lightweight web frontend)

---

## 📁 Project Structure

```text
task_planner_agent/
│
├── app.py              # Main Streamlit web application & UI logic
├── graph.py            # LangGraph workflow setup (nodes, edges, conditional routing)
├── nodes.py            # Node implementations calling OpenAI models
├── state.py            # Shared schema definitions (PlannerState TypedDict)
├── prompts.py          # Structured system prompt templates for LLM queries
├── requirements.txt    # Python dependencies
└── README.md           # Setup & usage instructions (this file)
```

---

## 📦 Setup Instructions

Follow these steps to get the application running locally on your machine.

### 1. Clone or Copy the Project
Ensure you are in the directory containing `task_planner_agent`.

### 2. Set Up a Virtual Environment (Recommended)
Create and activate a virtual environment to manage dependencies:

```bash
# Create virtual environment
python -m venv venv

# Activate it (Windows)
.\venv\Scripts\activate

# Activate it (macOS/Linux)
source venv/bin/activate
```

### 3. Install Dependencies
Install all required python packages:

```bash
pip install -r task_planner_agent/requirements.txt
```

### 4. Configure Your OpenAI API Key (Choose One)
- **Option A (Recommended):** Copy the API Key and paste it into the sidebar input field when running the Streamlit app.
- **Option B (Environment Variable):** Create a `.env` file in the root directory or set an environment variable:
  ```env
  OPENAI_API_KEY=your_openai_api_key_here
  ```

---

## 🏃 Running the Application

Start the web interface with a single command:

```bash
streamlit run task_planner_agent/app.py
```

Streamlit will compile the application and open it in your default web browser (typically at `http://localhost:8501`).

---

## 🧠 LangGraph Architecture Details

### The State
Shared state schema defined in `state.py`:
```python
class PlannerState(TypedDict):
    goal: str                     # Initial user prompt
    analysis: Dict[str, Any]      # Extracted subject, duration, and objective
    tasks: List[str]              # Generated task list
    prioritized_tasks: List[Dict] # Tasks labeled with High, Medium, or Low
    schedule: str                 # Markdown day-wise schedule
    final_plan: str               # Synthesized markdown plan
```

### Conditional Routing Logic
A conditional edge is placed after the task generation node (`generate_tasks`).
- If `len(state["tasks"]) > 15`:
  The graph routes to the `"summarize_tasks"` node, reducing the size of the list.
- If `len(state["tasks"]) <= 15`:
  The graph routes directly to `"prioritize_tasks"`.
