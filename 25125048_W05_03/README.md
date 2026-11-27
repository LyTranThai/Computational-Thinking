# Lab Assignment - Week 05: LangGraph & Loop Engineering with Deep Agents

- **Course:** Computational Thinking (25A01 - CS252)
- **Student ID:** 25125048
- **Full Name:** Lý Trần Thái
- **Personal Lab Repository:** https://github.com/LyTranThai/Computational-Thinking
- **Submission Week:** Week 05 — Exercise 03 (`25125048_W05_03`)

---

## 1. Submission Overview

This submission encapsulates comprehensive hands-on work with modern stateful AI orchestration and loop engineering frameworks:

1. **LangChain Foundations (`LangChain/`)**:
   - Fundamental abstractions: LCEL (LangChain Expression Language), prompt templates, output parsers, retrieval augmentation, and tool integration.
2. **LangGraph Academy System (`LangGraph/`)**:
   - Complete implementation of **Modules 0 through 6**:
     - *Module 0*: Environment and foundational setup.
     - *Module 1*: Graph routing, chains, and basic agentic memory.
     - *Module 2*: State management, reducers, schema isolation, message trimming/filtering, and SQLite persistence.
     - *Module 3*: Human-in-the-Loop (HITL), static and dynamic breakpoints, state editing, and time travel.
     - *Module 4*: Subgraphs, parallel execution, map-reduce architectures, and research assistants.
     - *Module 5*: Cross-thread persistence, user profile schemas, memory stores, and memory agents.
     - *Module 6*: Deployment workflows, assistant configurations, and handling double-texting.
3. **Loop Engineering with Deep Agents (`LoopEngineering/`)**:
   - Complete coverage of the DeepLearning.AI **Four-Loop Architecture**:
     - **L2 (Deep Agents Primer)**: Virtual sandboxed filesystem (`FilesystemBackend`), always-on memory (`AGENTS.md`), and on-demand progressive disclosure of skills (`SKILL.md`).
     - **L3 (The Agent Loop)**: Autonomous inner execution loop reviewing software requirement specifications.
     - **L4 (The Verification Loop)**: Separating author from evaluator via `RubricMiddleware`, objective criteria grading, and self-correction loops.
     - **L5 (The Event-Driven Loop)**: Webhook/event-driven triggers using a simulated Jira + Confluence Flask web application.
     - **L6 (The Hill-Climbing Loop)**: Meta-optimization across benchmark runs: an analyst LLM inspects failing traces to patch `AGENTS.md` and boost pass rates.
     - **Beginner Guide (`note.md`)**: In-depth explanations breaking down the theory and mechanics for beginner learners.

---

## 2. Directory Hierarchy

```text
25125048_W05_03/
├── README.md                                  # Submission overview and installation guide
├── AIusage.md                                 # Formal AI usage declaration & integrity log
├── requirements.txt                           # Unified dependencies across all modules
├── .env.example                               # Sanitized environment credentials template
├── .gitignore                                 # Git protection for .env, .venv, and caches
├── rule.md                                    # Strict secret management & guardrails
├── LangChain/                                 # LangChain Foundations module
│   ├── env_utils.py                           # Dynamic environment loader
│   ├── notebooks/                             # Foundational notebooks
│   ├── requirements.txt                       # Sub-module requirements
│   └── rule.md                                # Local secret policies
├── LangGraph/                                 # LangGraph Academy modules 0 to 6
│   ├── module-0/ ... module-6/                # Stateful agent workflows & notebooks
│   ├── execute_modules.py ...                 # Automated notebook execution runners
│   ├── mock_client.py                         # Mock deployment client
│   ├── requirements.txt                       # Sub-module requirements
│   └── rule.md                                # Local secret policies
└── LoopEngineering/                           # DeepLearning.AI Loop Engineering course
    ├── README.md                              # Course summary
    ├── note.md                                # Beginner-friendly architecture notes
    ├── rule.md                                # Secret safety & loop limit rules
    ├── requirements.txt                       # Sub-module requirements
    ├── deepagent_helpers.py                   # Deep agents harness adapter
    ├── visualization_helpers.py               # Markdown and matplotlib visualizers
    ├── hill_climbing.py                       # Meta-optimization analyst
    ├── run_history.py                         # Benchmark runner & trace loader
    ├── L2/                                    # Lesson 2: Deep Agents, A Primer (Notebook & Skills)
    ├── L3/                                    # Lesson 3: The Agent Loop (Notebook & Traces)
    ├── L4/                                    # Lesson 4: The Verification Loop (Notebook & Rubric)
    ├── L5_event_driven_no_notebook/           # Lesson 5: Event-Driven Jira + Confluence App
    └── L6/                                    # Lesson 6: Hill-Climbing Loop (Notebook & Benchmarks)
```

---

## 3. Installation & Environment Setup Guide

> [!IMPORTANT]
> **Virtual Environment Policy for Submission**:
> Local virtual environments (`.venv/`, `lc-academy-env/`) must **NEVER** be committed to Git or included in submission zip archives. 
> 
> *Reasons*:
> 1. **Size**: Pre-built virtual environments exceed **1.15 GB** due to binary wheels and cached packages, whereas the source repository is **< 10 MB**.
> 2. **Portability**: Virtual environment scripts (`python.exe`, `.bat`, `.sh`, `pyvenv.cfg`) hardcode absolute host machine paths and platform-specific compiled binaries that fail on other operating systems.
> 3. **Course Policy**: Course policies strictly forbid submitting virtual environments and node modules.

Follow the steps below to replicate the exact runtime environment cleanly on any machine:

### Step 1: Prerequisites
- **Python**: Version `3.12` or `3.13` (64-bit).
- **Git** (for cloning and version tracking).
- (Optional but recommended): [`uv`](https://github.com/astral-sh/uv) for ultra-fast package resolution.

### Step 2: Create a Virtual Environment

Navigate to the project root:
```bash
cd 25125048_W05_03
```

**Using standard Python `venv`:**
```bash
python -m venv .venv

# On Windows (PowerShell):
.\.venv\Scripts\Activate.ps1

# On Windows (Command Prompt):
.\.venv\Scripts\activate.bat

# On Linux / macOS:
source .venv/bin/activate
```

**Or using `uv` (faster alternative):**
```bash
uv venv .venv --python 3.13
.\.venv\Scripts\Activate.ps1
```

### Step 3: Install Required Dependencies

Install the unified requirements covering LangChain, LangGraph, and Loop Engineering:

```bash
# Using pip:
pip install --upgrade pip
pip install -r requirements.txt

# Or using uv (installs in ~5-10 seconds):
uv pip install -r requirements.txt
```

### Step 4: Register Jupyter Kernel

Register the virtual environment kernel so that VS Code and Jupyter notebooks execute in the exact environment:

```bash
python -m ipykernel install --user --name=w05-agents --display-name "Python (w05-agents)"
```

### Step 5: Configure Environment Secrets (`.env`)

Create a `.env` file in the project root (or inside `LangGraph/` and `LoopEngineering/`):

```bash
cp .env.example .env   # Or create a new .env file
```

Fill in your API credentials:
```env
GOOGLE_API_KEY=your_google_gemini_api_key_here
TAVILY_API_KEY=your_tavily_search_api_key_here

# Optional: LangSmith Tracing
LANGSMITH_TRACING=true
LANGSMITH_API_KEY=your_langsmith_api_key_here
LANGSMITH_PROJECT=loop-engineering
```

---

## 4. Key Environment Rules & Security Standards

In strict adherence to `rule.md`:

1. **Absolute Secret Protection**:
   - Zero hardcoded API keys. All keys (`GOOGLE_API_KEY`, `TAVILY_API_KEY`, `LANGSMITH_API_KEY`) are dynamically loaded at runtime using `dotenv.load_dotenv(find_dotenv())`.
   - `.env` files and `.tar.gz` archive artifacts are strictly excluded via `.gitignore`.
2. **Model Policy (Google Free Tier ONLY)**:
   - Chat and autonomous agents: `gemini-flash-lite-latest` (or `google_genai:gemini-flash-lite-latest`).
   - Embeddings: `gemini-embedding-001`.
   - Web Search: Tavily API (`tavily-python`).
   - Deprecated or paid-tier models (OpenAI, Anthropic, `gemini-1.5-flash`, `gemini-2.5-flash`) are eliminated.
3. **Agent Loop Guardrails**:
   - Explicit recursion limits (`max_turns`, `ModelCallLimitMiddleware`, `max_iterations`) and request timeouts are configured across all agents to prevent infinite loops and quota exhaustion.

---

## 5. Running the Course Notebooks

With the `.venv` activated:

1. **LangGraph Modules**:
   - Open any notebook inside `LangGraph/module-1/` through `LangGraph/module-6/`.
   - Select the `Python (w05-agents)` kernel.
   - Run cells sequentially to observe stateful graph routing, persistence, and human-in-the-loop workflows.
2. **Loop Engineering with Deep Agents**:
   - **L2**: Open `LoopEngineering/L2/L2.ipynb` to see the Deep Agents filesystem and progressive skills disclosure in action.
   - **L3**: Open `LoopEngineering/L3/L3.ipynb` to run the software requirements analysis loop.
   - **L4**: Open `LoopEngineering/L4/L4.ipynb` to observe the evaluator rubric and multi-turn self-correction.
   - **L5**: Run the local event-driven app:
     ```bash
     cd LoopEngineering/L5_event_driven_no_notebook
     python app.py
     ```
     Open `http://localhost:5050` to test Jira + Confluence event triggers.
   - **L6**: Open `LoopEngineering/L6/L6.ipynb` to inspect historical failure traces and apply automated hill-climbing patches to `AGENTS.md`.

---

## 6. AI Usage Declaration

| Task / Component | AI Tool / Model | Purpose / Prompt Description | Student Verification & Human Oversight |
| :--- | :--- | :--- | :--- |
| **Model Migration & Adaptation** | Antigravity AI (Gemini 3.8 Flash) | Refactored notebook model invocations from OpenAI (`gpt-5.4-mini`, `gpt-5.5`) to Google Free Tier (`gemini-flash-lite-latest`). | Inspected parameter bindings and verified zero remaining OpenAI/Anthropic references. |
| **Course Asset Unpacking & Alignment** | Antigravity AI (Gemini 3.8 Flash) | Unpacked and organized course workspaces, prebaked traces, and helper scripts into self-contained lesson directories. | Validated folder structures, file hashes, and relative path dependencies. |
| **Verification & Local Execution** | Antigravity AI (Gemini 3.8 Flash) | Verified `L2.ipynb` live execution with the Google Generative AI backend; confirmed poem generation into `/poems/`. | Inspected generated poem files, token traces, and runtime logs. |
| **Educational Documentation** | Antigravity AI (Gemini 3.8 Flash) | Authored `note.md` and installation guide explaining the Four-Loop Architecture for beginner learners. | Reviewed and approved technical explanations, diagrams, and setup instructions. |

---

## 7. Academic Integrity Pledge

I hereby certify that all code executions, graph architectures, and analyses in this repository represent my own work and educational progress. AI tools were utilized strictly in an assistive capacity for debugging, refactoring model calls to Google Free Tier, and formatting documentation in compliance with course policies.

---
*Verified for HCMUS FIT CS252 - Computational Thinking (Class 25A01).*
