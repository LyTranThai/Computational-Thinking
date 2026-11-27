# Lab Assignment - Week 06: Standalone ASR Pipeline & GPU Throughput Optimization

- **Course:** Computational Thinking (25A01 - CS252)
- **Student ID:** 25125048
- **Full Name:** Lý Trần Thái
- **Personal Lab Repository:** https://github.com/LyTranThai/Computational-Thinking
- **Group Final Project Repository:** `CS_Comp/Final_Project` (Prompt-Guided Navigation in Lecture Videos)
- **Submission Week:** Week 06
- **Requirement Document:** `Lab06-OpenStreetMap API-OpenWeather API.md`
- **Exercise Count (YY):** 01 (Alternative Individual Project Contribution Track)

---

## 1. Assignment Overview & Completed Exercises

Per course syllabus and `Lab06-OpenStreetMap API-OpenWeather API.md`:
> *"Alternatively, students may submit their individual contributions (at least 1 product feature) to the group project instead of developing a separate website. In this case, each student must clearly explain their specific contributions and provide supporting evidence, including relevant source code, a video demonstration, an AI usage declaration, and Git commit history."*

This submission delivers **Exercise 01**, covering the end-to-end design, implementation, debugging, and empirical optimization of **Phase 1: Standalone Speech-to-Text (STT) Pipeline (`lecture_stt`)** for our Multimodal Lecture Video Navigation system.

| Exercise | Topic & Scope | Deliverables Included | Status |
| :--- | :--- | :--- | :---: |
| **Exercise 01** | Standalone ASR Module, VAD Bug Resolution & GPU Memory Auto-Tuning | • Individual Feature Contribution Report (`feature_contribution_report.md`)<br>• Execution & Reproduction Instructions (`execution_instructions.md`)<br>• Source Code Excerpts & Benchmark Evidence (`src_summary_and_evidence.md`)<br>• Lab Requirement (`requirement.md`)<br>• AI Usage Declaration (`AIusage.md`)<br>• Extracted Git Commit History (`Git Commit Log.md`) | **Completed (100%)** |

---

## 2. Directory Hierarchy

Following the exact submission hierarchy defined in `Policies.md`:

```text
25125048_W06_01/
├── README.md                                  # AI Usage Declaration, Lab 06 Overview, Feature summary
├── AIusage.md                                 # Formal AI usage log & course integrity declaration
├── Git Commit Log.md                          # Extracted Git commit history (Course policy naming)
├── gitlog.md                                  # Git commit history companion (Requirement naming)
└── Exercise01/                                # Exercise 01: Standalone STT Pipeline Feature & GPU Optimization
    ├── feature_contribution_report.md         # Main technical report (CT 4 pillars, architecture, VAD & GPU fix)
    ├── execution_instructions.md              # Setup, CLI usage recipes, and benchmark reproduction guide
    ├── requirement.md                         # Lab 06 requirement specification
    ├── src_summary_and_evidence.md            # Code excerpts, benchmark evidence tables, and video placeholder
    ├── AIusage.md                             # AI usage declaration companion
    ├── Git Commit Log.md                      # Git log companion
    └── gitlog.md                              # Git log companion
```

---

## 3. Executive Technical Summary of the Contribution

1. **Clean OOP & Hexagonal Architecture**:
   - Implemented `lecture_stt` as an isolated subproject under `Final_Project/lecture_stt`.
   - Applied **SOLID principles**, isolating domain models (`WordToken`, `SpeechSegment`) from CTranslate2 and FFmpeg adapters.
2. **Dynamic Hardware Autotuning & 60% VRAM Safety Ceiling**:
   - Developed `GPUManager` querying native Windows Driver API (`nvcuda.dll`) to introspect active VRAM.
   - Enforced an automated batch resolution algorithm that dynamically scales batch sizes while strictly adhering to a **60% GPU memory ceiling** (`--gpu-cap 0.60`), preventing CUDA OOM crashes.
3. **Throughput Scaling via Batched Inference**:
   - Integrated `faster_whisper.BatchedInferencePipeline`, scaling throughput up to **232.2x real-time** on an NVIDIA GeForce RTX 2050 (4GB VRAM).
4. **Empirical Problem Solving**:
   * **VAD Over-Cutting Bug**: Identified aggressive clipping in Silero VAD on continuous academic monologues; resolved via `--no-vad` and thresholding, driving Word Error Rate down from ~98% to **12.16%** on `medium` and **13.82%** on `large-v3-turbo` over a 54.76-minute real-world lecture audio benchmark (`4320211.wav`).
   * **GPU Underutilization (< 1%)**: Saturated GPU tensor throughput using dynamic batching while maintaining full memory safety (< 54.8% peak VRAM allocated).
5. **Conclusive Model Recommendation (`base`)**:
   * Rigorous benchmarking across 5 Whisper models demonstrated that **`base` (74M) is the best overall model**.
   * Achieving **175.5x real-time speedup** (only 18.72s for a 55-minute lecture) and **77.81% accuracy** with just **36.8% VRAM usage**, `base` eliminates the 2x runtime overhead of `small` (which only gains 1.64% accuracy) and avoids the heavy 4.6x latency and VRAM burden of `medium`/`large-v3-turbo`.
6. **Video Demonstration**: Recorded by the student to demonstrate the working CLI, dynamic hardware logging, and exported millisecond-aligned JSON outputs.

---

## 4. Formal AI Usage Declaration Summary

| Task / Component | AI Tool / Model | Exact Prompt / Purpose | Human Verification & Oversight |
| :--- | :--- | :--- | :--- |
| **Lab 06 Scope Analysis** | Antigravity AI (Gemini 3.8 Flash) | Analyzed alternative submission track in `Lab06-OpenStreetMap API-OpenWeather API.md` allowing individual product feature contributions to group project. | Confirmed submission scope (`YY: 01`), verified alignment with course `Policies.md`, and directed Stage 1 workflow. |
| **VAD Diagnosis & Optimization** | Antigravity AI (Gemini 3.8 Flash) | Investigated root cause of ~98% WER during continuous lecture transcription caused by Silero VAD over-aggressive clipping; formulated `--no-vad` and thresholding solution. | Tested fix on 54.76-minute lecture audio, confirmed reduction of WER to 12.16% on `medium`, and approved design adjustments. |
| **GPU Memory Auto-Tuning & Batch Scaling** | Antigravity AI (Gemini 3.8 Flash) | Formulated dynamic VRAM profiling algorithm querying `nvcuda.dll` and integrating `BatchedInferencePipeline` within a strict 60% memory ceiling (`--gpu-cap 0.60`). | Ran test suite and benchmark scripts on physical NVIDIA GeForce RTX 2050 (4GB VRAM), confirming peak memory stayed within 54.8% (< 60%). |
| **Empirical Benchmark & WER Calculation** | Antigravity AI (Gemini 3.8 Flash) | Executed dynamic programming Levenshtein alignment (`evaluate_all_models.py`) against 8,706 ground-truth words from Earnings-21 benchmark dataset. | Inspected alignment output tables, verified real-time speedup calculations (up to 232.2x), and confirmed accuracy metrics. |
| **Documentation & Packaging Architecture** | Antigravity AI (Gemini 3.8 Flash) | Formatted markdown reports, execution instructions, AI usage declaration, and Git commit log per course hierarchy guidelines. | Audited file paths, links, verified absence of binary cache / `.venv` artifacts, and approved deliverables. |

*(Full details in [AIusage.md](AIusage.md)).*
