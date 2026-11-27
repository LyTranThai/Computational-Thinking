# AI Usage Declaration: Week 05

- **Student Name:** Lý Trần Thái  
- **Student ID:** 25125048  
- **Course:** Computational Thinking (25A01 - CS252)  
- **Topic:** LangGraph State Architecture & Loop Engineering with Deep Agents  
- **Submission Week:** Week 05 (`25125048_W05_03`)  

---

## 1. Formal AI Usage Log Entries

– **Google Antigravity AI (Gemini 3.8 Flash)**, Google DeepMind / Google Antigravity IDE, accessed 16:50 on November 20, 2026, prompt: *“I am continuing work on my LangGraph course in the repository: C:\Users\Admin\Desktop\CS_Comp\Lab\25125048_W05_03 ... Check the repository and assist me with the next task or next course module. Start with an implementation plan only.”*, used to audit existing subdirectories (`LangChain/`, `LangGraph/`, `LoopEngineering/`), verify virtual environment linkages, identify missing course helper scripts and assets, and formulate a phased implementation plan compliant with secret management (`rule.md`) and Google Free Tier policy. Student reviewed and approved the implementation plan prior to code modifications.

– **Google Antigravity AI (Gemini 3.8 Flash)**, Google DeepMind / Google Antigravity IDE, accessed 17:01 on November 20, 2026, prompt: *“tar -czvf loop_assets.tar.gz ... It does not allow outer to download”*, used to diagnose terminal syntax errors (`tar: Cowardly refusing to create an empty archive`), provide corrected archiving commands (`tar --exclude="loop_assets.tar.gz" -czvf loop_assets.tar.gz .`), and offer three alternative mechanisms to extract files from the remote Jupyter container. Student executed the commands, downloaded `loop_assets.tar.gz`, and staged it in `LoopEngineering/`.

– **Google Antigravity AI (Gemini 3.8 Flash)**, Google DeepMind / Google Antigravity IDE, accessed 17:42 on November 20, 2026, prompt: *“Done [assets extracted]”*, used to unpack `loop_assets.tar.gz`, organize self-contained lesson directories (`L2/`, `L3/`, `L4/`, `L5_event_driven_no_notebook/`, `L6/`), refactor all model calls from OpenAI (`gpt-5.4-mini`, `gpt-5.5`) to Google Free Tier (`gemini-flash-lite-latest`), patch Windows path traversal checks in `deepagents.backends.FilesystemBackend`, and verify live execution of `L2.ipynb` poet agent generating four poems into `primer_workspace/poems/`. Student reviewed the generated poems, token traces, and runtime outputs.

– **Google Antigravity AI (Gemini 3.8 Flash)**, Google DeepMind / Google Antigravity IDE, accessed 17:50 on November 20, 2026, prompt: *“Add a readme to briefly explain the submission ... Should I delete all the venv, add installation guide in readme ... Add AI usage”*, used to draft `note.md` explaining the Four-Loop Architecture for beginner learners, author a comprehensive `README.md` with full installation and setup instructions, construct unified `requirements.txt` and `.env.example`, configure Git ignore boundaries for local venvs, and generate this formal `AIusage.md`. Student audited directory structure, approved installation instructions, and verified compliance with academic integrity guidelines.

---

## 2. Course Policy Compliance Table

| Task / Component | AI Tool / Model | Exact Prompt / Purpose | Human Verification & Oversight |
| :--- | :--- | :--- | :--- |
| **Repository & Environment Audit** | Antigravity AI (Gemini 3.8 Flash) | Audited repository structure, Python 3.13 `.venv` junction, active API keys, and missing companion scripts across `LoopEngineering/`. | Inspected dependency list, verified package versions, and confirmed Google Free Tier constraints (`gemini-flash-lite-latest`). |
| **Classroom Extraction & Terminal Troubleshooting** | Antigravity AI (Gemini 3.8 Flash) | Resolved `tar` syntax error and provided direct terminal download / UI unhiding procedures for JupyterLab. | Ran commands in classroom terminal, validated archive contents, and downloaded `loop_assets.tar.gz`. |
| **Model Migration to Google Free Tier** | Antigravity AI (Gemini 3.8 Flash) | Replaced OpenAI references (`gpt-5.4-mini`, `gpt-5.5`) across all notebooks and helper scripts with `google_genai:gemini-flash-lite-latest`. | Audited all replaced lines, verified zero remaining OpenAI/Anthropic references, and confirmed compliance with `rule.md`. |
| **Windows Path & Execution Verification** | Antigravity AI (Gemini 3.8 Flash) | Diagnosed and resolved Windows path resolution edge cases with `FilesystemBackend` in `L2.ipynb`; ran live poet agent. | Verified live execution, inspected output markdown files (`haiku.md`, `limerick.md`, `sonnet.md`, `acrostic.md`), and checked exit status. |
| **Educational Documentation (`note.md`)** | Antigravity AI (Gemini 3.8 Flash) | Synthesized the Four-Loop Architecture (Inner Agent, Verification, Event-Driven, Hill-Climbing) into a beginner-friendly markdown guide. | Verified technical accuracy against DeepLearning.AI course material, reviewed Mermaid diagrams, and approved explanations. |
| **Submission README & Setup Guide** | Antigravity AI (Gemini 3.8 Flash) | Authored root `README.md` containing submission overview, directory tree, installation guide (`venv`/`uv`), and environment policies. | Reviewed setup steps, confirmed command syntax for Windows and Linux, and approved project presentation. |
| **Repository Hygiene & Secret Protection** | Antigravity AI (Gemini 3.8 Flash) | Configured `.gitignore` to strictly exclude local `.venv/`, `lc-academy-env/`, and live `.env` files; generated `.env.example`. | Audited `git status --ignored` to guarantee zero credentials or binary bloat are tracked. |

---

## 3. Academic Integrity Pledge

I hereby declare that all graph implementations, model adaptations, code executions, and documentation presented in this submission represent my own scholarly work and verified technical progress. Generative AI tools were utilized strictly in an assistive capacity for script scaffolding, model migration, debugging, educational summarization, and formatting compliance in accordance with the HCMUS FIT CS252 academic integrity policies.

**Student Signature:** Lý Trần Thái  
**Date:** November 20, 2026  
*Verified for HCMUS FIT CS252 - Computational Thinking (Class 25A01).*
