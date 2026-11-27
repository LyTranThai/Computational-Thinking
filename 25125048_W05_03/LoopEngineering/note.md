# Loop Engineering with LangChain: Deep Agents
## Comprehensive Beginner-Friendly Course Notes & Architecture Guide

Welcome! This guide explains the core concepts of **Loop Engineering** and breaks down every module and notebook in this course in clear, simple terms.

---

## 1. What is "Loop Engineering"?

### The Problem with "One-Shot" Prompting
When people first learn to use Large Language Models (LLMs), they usually start with **prompt engineering**: writing a single, detailed prompt and hoping the model gets everything right in one go.

For simple questions, one-shot prompting works great. But for complex real-world tasks—like analyzing a messy 10-page software requirements specification, writing verified code, or auditing security rules—one-shot prompting almost always fails because:
1. **Context clutter**: The model gets confused by too many instructions at once.
2. **Blind execution**: If the model makes a mistake in step 2, it keeps going and compounds the error.
3. **No self-correction**: The model never stops to check its own work against an objective standard.

### The Shift: Prompt Engineering $\rightarrow$ Harness & Loop Engineering
Instead of trying to write the "perfect prompt," **Loop Engineering** wraps the LLM inside an intelligent software harness that:
- Gives the model tools (a virtual filesystem, search, APIs).
- Organizes instructions so the model only reads what it needs, when it needs it.
- Automatically checks the model's output using evaluators and tests.
- Re-triggers the agent with concrete feedback until the work passes quality standards.
- Optimizes the system across runs by learning from past mistakes.

```mermaid
flowchart TD
    subgraph L1 ["Loop 1: Inner Agent Loop"]
        Plan["1. Plan & Think"] --> Action["2. Take Action / Call Tool"]
        Action --> Observe["3. Read Result / File"]
        Observe --> Plan
    end

    subgraph L2 ["Loop 2: Verification Loop"]
        Deliverable["analysis.md"] --> Grader["Evaluator / Rubric"]
        Grader -->|Fails Criteria| Feedback["Actionable Feedback"]
        Feedback --> Plan
        Grader -->|Passes Criteria| Approved["Approved Output"]
    end

    subgraph L3 ["Loop 3: Event-Driven Loop"]
        Event["Jira Ticket Created / Confluence Edited"] --> RunAgent["Trigger Agent Run"]
        RunAgent --> L1
    end

    subgraph L4 ["Loop 4: Hill-Climbing Loop"]
        Traces["Historical Run Traces (v1)"] --> Analyst["Analyst Agent"]
        Analyst --> Patch["Propose AGENTS.md Patch"]
        Patch --> EvalV2["Re-test on Benchmark (v2)"]
    end
```

---

## 2. The Four-Loop Architecture at a Glance

The course structures autonomous agent reliability into four concentric loops:

| Loop | Name | What it does | Real-world analog |
| :--- | :--- | :--- | :--- |
| **Loop 1** | **Inner Agent Loop** | The agent reasons, uses tools, writes notes, and creates files. | A developer working at their desk drafting a report. |
| **Loop 2** | **Verification Loop** | An evaluator compares the deliverable to a strict rubric and sends it back for revision if flawed. | A senior tech lead reviewing a junior developer's pull request. |
| **Loop 3** | **Event-Driven Loop** | The system automatically kicks off runs when tickets are created or wiki pages are edited. | A CI/CD pipeline triggered by a Git push or a webhook. |
| **Loop 4** | **Hill-Climbing Loop** | An analyst reviews past failure patterns across dozens of runs and patches the agent's instructions. | A team retrospective where you update team guidelines to prevent repeat bugs. |

---

## 3. Detailed Notebook Walkthroughs

---

### [L2: Deep Agents, A Primer](file:///C:/Users/Admin/Desktop/CS_Comp/Lab/25125048_W05_03/LoopEngineering/L2/L2.ipynb)
> **Core Concept:** Sandboxed Filesystems and Progressive Disclosure of Skills.

#### What problem does this solve?
Traditional chatbots operate entirely in raw chat history. If you give an agent 20 different guides and instruction manuals, you fill up the context window with thousands of tokens before the agent even begins.

#### Key Mechanics in L2:
1. **The Sandboxed Filesystem (`FilesystemBackend`)**:
   - The agent is given access to a real directory on disk (`primer_workspace/`), but `virtual_mode=True` makes that directory appear as root `/`.
   - The agent cannot escape to parent folders, protecting secrets like `.env`.
   - The output is real files on disk (`/poems/haiku.md`), not text buried in chat messages.

2. **Instruction Architecture (The Three Tiers)**:
   - **`system_prompt`**: A tiny, fixed instruction (e.g. *"Your instructions are in /memories/AGENTS.md"*).
   - **`AGENTS.md` (Always-On Memory)**: Loaded into prompt context at the start of every run. Sets the general role and core rules.
   - **`SKILL.md` (Progressive Disclosure)**: Specialized procedures living in `/skills/<skill_name>/SKILL.md`. Only the skill `name` and short `description` are loaded initially. When the agent decides it needs that skill, it calls `read_file("/skills/haiku/SKILL.md")` to read the rules! 
   - **Why this matters**: 20 skills cost only 20 lines of context, not 20 full documents!

3. **The Poet Agent Demo**:
   - The agent is asked to write four forms of poems about the Boston Red Sox: Haiku, Limerick, Sonnet, and an Acrostic on "BOSTON".
   - It reads `AGENTS.md`, determines which skills apply, reads each `SKILL.md` one by one, writes the poem to `/poems/<form>.md`, and finishes within its turn cap (`ModelCallLimitMiddleware`).

---

### [L3: The Agent Loop](file:///C:/Users/Admin/Desktop/CS_Comp/Lab/25125048_W05_03/LoopEngineering/L3/L3.ipynb)
> **Core Concept:** The Inner Execution Cycle for Complex Tasks.

#### What problem does this solve?
Real-world software requirements (PRDs, Jira tickets) are notoriously ambiguous, incomplete, or contradictory. A human analyst has to read the ticket, find what's missing, consider edge cases, and write an analysis document.

#### Key Mechanics in L3:
1. **The Requirements Review Agent**:
   - Built via `build_review_agent()`.
   - Reads instructions from [workspace/memories/AGENTS.md](file:///C:/Users/Admin/Desktop/CS_Comp/Lab/25125048_W05_03/LoopEngineering/workspace/memories/AGENTS.md).
   - Has a custom tool `fetch_requirement(ticket_id)` to fetch simulated Jira tickets (e.g. `NOTIF-205`).

2. **The Execution Stages**:
   AGENTS.md guides the agent through an orderly procedure:
   - **Stage 1 (Fetch)**: Retrieve the requirement document.
   - **Stage 2 (Take Notes)**: Jot initial observations down into `/scratchpad.md`.
   - **Stage 3 (Draft)**: Write the formal findings into `/analysis.md`.
   - **Stage 4 (Verify)**: Double-check that all sections (Ambiguities, Missing Requirements, Edge Cases, Security) are populated.

3. **Traces & Inspection**:
   - The notebook inspects the step-by-step trace: which tools were called, which files were written, and renders a side-by-side comparison between the raw ticket and the generated `analysis.md`.

---

### [L4: The Verification Loop](file:///C:/Users/Admin/Desktop/CS_Comp/Lab/25125048_W05_03/LoopEngineering/L4/L4.ipynb)
> **Core Concept:** Evaluators, Rubrics, and Self-Correction.

#### What problem does this solve?
When an agent finishes its work, asking it *"Are you sure you did a good job?"* results in **sycophancy**—the agent almost always says yes, even when it missed critical requirements.

#### Key Mechanics in L4:
1. **Separating the Author from the Grader**:
   - We introduce `RubricMiddleware`.
   - When the review agent stops and thinks it is finished, control is intercepted before returning to the user.
   - A distinct **Grader LLM** receives a strict, objective grading rubric (`DEFAULT_RUBRIC`).

2. **The Rubric Evaluation**:
   - The grader uses `read_file` to read the actual `/analysis.md` file produced by the agent.
   - It grades each criterion (e.g., *Are ambiguities specific and actionable? Are edge cases concrete?*).
   - If **any criterion fails**:
     - The grader generates specific, targeted critique.
     - The middleware feeds that critique directly back into the agent loop as new input.
     - The agent revises `/analysis.md`.
   - This loop repeats up to `MAX_RUBRIC_ITERATIONS` until the report passes or hits the iteration cap.

3. **Visualization**:
   - The notebook plots the progression across revision rounds: seeing scores improve from Round 1 $\rightarrow$ Round 2 $\rightarrow$ Passed!

---

### [L5: The Event-Driven Loop (Interactive App)](file:///C:/Users/Admin/Desktop/CS_Comp/Lab/25125048_W05_03/LoopEngineering/L5_event_driven_no_notebook/README.md)
> **Core Concept:** Asynchronous System Triggers & Human-in-the-Loop.

#### Why isn't this a notebook?
Lesson 5 is a standalone, local web application simulating **Atlassian Jira + Confluence** (running on Flask at `http://localhost:5050`). Real agents don't wait for humans to click "Run Cell" in a Jupyter notebook—they listen for events!

#### Key Mechanics in L5:
1. **Confluence as the Source of Truth**:
   - Requirement pages live in Confluence. The agent only reads them; it is never allowed to edit the requirement itself.
2. **Jira as the Task Queue**:
   - Creating a Jira ticket triggers the background agent runner (`automation.py`).
   - If someone edits the Confluence requirement while a ticket is still Open, the agent re-runs automatically!
3. **Agent Outputs as New Pages**:
   - The bot writes its report to a new Confluence page with full version history and visual diffs.
4. **Human Decides "Done"**:
   - The AI agent provides analysis and suggestions, but only a human product manager or engineer can click **Mark Done**.

---

### [L6: The Hill-Climbing Loop](file:///C:/Users/Admin/Desktop/CS_Comp/Lab/25125048_W05_03/LoopEngineering/L6/L6.ipynb)
> **Core Concept:** Meta-Optimization Across Historical Runs.

#### What problem does this solve?
Even with Loop 1 (Agent) and Loop 2 (Verification), an agent might consistently fail on certain classes of tickets. How do we systematically improve the entire system over time without human engineers spending hours manually tweaking prompts?

#### Key Mechanics in L6:
1. **The Run History (Batch v1)**:
   - We run the agent across a benchmark suite of 5 diverse requirement documents (Authentication, Notification, Payments, Access Control, Alert Escalation).
   - We collect the traces and rubric outcomes in `run_history/v1/`.
   - We observe recurring failure modes: for example, the agent consistently struggles to spot silent error suppression.

2. **The Analyst Agent (`propose_harness_change`)**:
   - A meta-agent (the "Analyst") inspects the failed traces, extracts exact quotes as evidence, and diagnoses the root cause.
   - It outputs a structured `HarnessChange` (Pydantic model) specifying:
     - Target (prompt/tool/grader)
     - Issue description
     - Evidence quotations
     - Exact Markdown text to insert under a specific heading in `AGENTS.md`.

3. **Applying the Patch & Measuring Gains (v2)**:
   - The change is automatically spliced into `AGENTS.md` using `apply_change()`.
   - The entire benchmark suite is rerun under the new harness (`v2`).
   - The notebook plots the before-and-after pass rates side-by-side, proving whether the hill-climbing iteration produced a measurable improvement!

---

## 4. Environment Rules & Model Configuration

In this workspace, we adhere strictly to the following standards:
1. **Secret Safety ([rule.md](file:///C:/Users/Admin/Desktop/CS_Comp/Lab/25125048_W05_03/LoopEngineering/rule.md))**:
   - API keys are never hardcoded in `.py`, `.ipynb`, or `.json` files.
   - Credentials load dynamically via `.env` using `find_dotenv()`.
   - Version control ignores `.env`, `*.env`, and `.tar.gz` archives.
2. **Google Free Tier Policy**:
   - Chat & agent workflows use `google_genai:gemini-flash-lite-latest`.
   - Embeddings use `gemini-embedding-001`.
   - Avoid OpenAI, Anthropic, or zero-quota models.
3. **Execution Guardrails**:
   - All agent loops use recursion caps (`max_turns`, `ModelCallLimitMiddleware`, `max_iterations`) to prevent infinite looping and preserve API quotas.

---

## 5. Quick Reference: Where to Start?

- **Want to understand how Deep Agents work?** $\rightarrow$ Open [L2/L2.ipynb](file:///C:/Users/Admin/Desktop/CS_Comp/Lab/25125048_W05_03/LoopEngineering/L2/L2.ipynb).
- **Want to see an agent review requirements?** $\rightarrow$ Open [L3/L3.ipynb](file:///C:/Users/Admin/Desktop/CS_Comp/Lab/25125048_W05_03/LoopEngineering/L3/L3.ipynb).
- **Want to see automated rubric grading?** $\rightarrow$ Open [L4/L4.ipynb](file:///C:/Users/Admin/Desktop/CS_Comp/Lab/25125048_W05_03/LoopEngineering/L4/L4.ipynb).
- **Want to see Jira/Confluence webhooks in action?** $\rightarrow$ Run `python app.py` inside [L5_event_driven_no_notebook/](file:///C:/Users/Admin/Desktop/CS_Comp/Lab/25125048_W05_03/LoopEngineering/L5_event_driven_no_notebook/).
- **Want to see self-improving prompt optimization?** $\rightarrow$ Open [L6/L6.ipynb](file:///C:/Users/Admin/Desktop/CS_Comp/Lab/25125048_W05_03/LoopEngineering/L6/L6.ipynb).
