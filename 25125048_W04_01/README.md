# Lab Assignment - Week 04: Multimodal Lecture Video Navigation (Feature Research & Pre-Implementation)

- **Course:** Computational Thinking (25A01 - CS252)
- **Student ID:** 25125048
- **Full Name:** Lý Trần Thái
- **Personal Lab Repository:** https://github.com/LyTranThai/Computational-Thinking
- **Group Final Project Repository:** `CS_Comp/Final_Project` (Features Specification: Prompt-Guided Navigation in Lecture Videos)
- **Submission Week:** Week 04
- **Requirement Document:** `requirement.md`

---

> [!IMPORTANT]
> **Week 04 Phase Emphasis: Research & Pre-Implementation**  
> In accordance with project milestones, **Week 04 is dedicated to comprehensive empirical research, benchmark evaluation, hardware feasibility analysis, and architecture design**. The goal is to derisk the engineering pipeline and validate model viability (VRAM memory budget, accuracy benchmarks on TED-LIUM / VLSP / ChartQA, and temporal synchronization logic) prior to the **Week 05 full-scale implementation sprint**. Full production coding, model weights deployment, and end-to-end integration will be delivered in Week 05 based directly on this work.

---

## 1. Assignment Overview & Completed Exercises

This submission comprises **Exercise 01**, covering the end-to-end research, algorithmic specification, feasibility testing, and architectural design for two core multimodal capabilities:
1. **Automated Speech Recognition (ASR)** for academic lecture speech (English & Vietnamese).
2. **Chart & Graph Visual Processing & De-Rendering** into structured tabular data from slide keyframes.

| Exercise | Topic & Scope | Deliverables Included | Status |
| :--- | :--- | :--- | :--- |
| **Exercise 01** | Feature Research, Algorithmic Benchmarks & Feasibility Prototype | • Comprehensive Feature Development Report (`development_report.md`)<br>• In-depth ASR Research Report (`asr_for_lecture_videos_report.md`)<br>• In-depth Chart/Graph Research Report (`chart_graph_processing_report.md`)<br>• Feasibility Verification Script (`prototype_feasibility_check.py`)<br>• Local Execution Verification Log (`execution_log.txt`)<br>• Synchronized Multimodal Prototype Output (`prototype_summary_output.md`)<br>• Execution Instructions Guide (`execution_instructions.md`)<br>• Original Requirement (`requirement.md`) | Completed (100% Research & Feasibility Verified) |

---

## 2. Directory Hierarchy

Following the exact structure required by `Policies.md`:

```text
25125048_W04_01/
├── README.md                                  # AI Usage Declaration, project overview & research emphasis
├── AIusage.md                                 # Formal AI usage log & course integrity declaration
├── Git Commit Log.md                          # Extracted Git commit history (Course policy naming)
├── gitlog.md                                  # Dedicated git log export (Requirement naming)
└── Exercise01/                                # Exercise 01: Feature Research & Feasibility Study
    ├── development_report.md                  # Main development report (Spec-Kit & CT 4 pillars)
    ├── asr_for_lecture_videos_report.md       # Deep-dive benchmark research on ASR models
    ├── chart_graph_processing_report.md       # Deep-dive benchmark research on Chart/Graph VLMs
    ├── prototype_summary_output.md            # Synchronized multimodal timeline prototype output
    ├── prototype_feasibility_check.py         # Hardware & alignment verification prototype script
    ├── execution_log.txt                      # Execution verification terminal log
    ├── execution_instructions.md              # Setup and execution guide per course policy
    ├── AIusage.md                             # AI usage declaration companion
    ├── gitlog.md                              # Git commit history companion
    └── requirement.md                         # Original exercise requirement
```

---

## 3. AI Usage Declaration

In compliance with the HCMUS FIT course academic integrity policy (CS252), the table below documents all AI assistance utilized during this research phase:

| Task / Component | AI Tool / Model | Purpose / Prompt Description | Student Verification & Human Oversight |
| :--- | :--- | :--- | :--- |
| **Research Synthesis & Benchmark Evaluation** | Antigravity AI (Gemini 3.8 Flash) | Synthesized benchmark metrics (WER, Relaxed Accuracy) from academic datasets (TED-LIUM v3, VLSP 2020, VIVOS, ChartQA, Omni-Chart-600K) and weighted ranking matrices. | Verified model architectural trade-offs, INT8 quantization feasibility, and alignment with target RTX 3060 12GB hardware budget. |
| **Development Report Drafting** | Antigravity AI (Gemini 3.8 Flash) | Structured the comprehensive development report using the Four Pillars of Computational Thinking (Decomposition, Pattern Recognition, Abstraction, Algorithm Design) and Spec-Kit principles. | Emphasized the Week 04 Research Phase vs. Week 05 Implementation Sprint, refined technical arguments, and approved timeline models. |
| **Feasibility Verification Prototype** | Antigravity AI (Gemini 3.8 Flash) | Assisted in structuring `prototype_feasibility_check.py` to introspect hardware constraints, verify VRAM budgets, and simulate the temporal alignment between speech and extracted chart data. | Executed the Python script locally on Windows 11, verified zero-error execution, and inspected generated output tables. |
| **Folder Organization & Submission Compliance** | Antigravity AI (Gemini 3.8 Flash) | Formatted directory structure, AI Declaration table, and Git Commit Log according to `Policies.md`. | Audited file locations, file names, and ensured no forbidden build artifacts or virtual environments are included. |

---

## 4. Academic Integrity Pledge

I hereby certify that all research evaluations, benchmark analyses, and architectural proposals presented in this submission represent my own scholarly investigation and design decisions. AI tools were utilized strictly in an assistive capacity for structuring documentation, synthesizing benchmark metrics, and organizing submission files in compliance with course policies.

---
*Verified for HCMUS FIT CS252 - Computational Thinking (Class 25A01).*
