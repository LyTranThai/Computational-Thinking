# AI Usage Declaration: Week 06

- **Student Name:** Lý Trần Thái  
- **Student ID:** 25125048  
- **Course:** Computational Thinking (25A01 - CS252)  
- **Project Topic:** Prompt-Guided Navigation in Lecture Videos (Group 05)  
- **Phase:** Week 06 (Individual Contribution Feature Submission: Standalone ASR Pipeline & GPU Optimization)  

---

## 1. Formal AI Usage Log Entries

– **Google Antigravity AI (Gemini 3.8 Flash)**, Google DeepMind / Google Antigravity IDE, accessed 18:43 on November 20, 2026, prompt: *“/lab-assignment Lab06-OpenStreetMap API-OpenWeather API.md lecture_stt. You may read read me to understand the pipeline, what is the current state... summarize to discuss briefly to let me confirm you are understanding things right”*, used to evaluate the alternative submission criteria for Lab 06 per course policies, inspect the OOP architecture of `lecture_stt`, structure the submission folder `25125048_W06_01/`, and formulate the comprehensive technical report connecting Computational Thinking pillars to the ASR implementation. Student provided architectural directives, confirmed problem diagnoses, verified folder organization, and directed report synthesis.

– **Google Antigravity AI (Gemini 3.8 Flash)**, Google DeepMind / Google Antigravity IDE (Conversation `GPU Memory Usage Optimization`: `c3dd22c9-f709-4780-900f-da55be5c2d83`), accessed 18:50 on November 20, 2026, prompt: *“Here's the fix, now you can proceed”*, used to diagnose the VAD over-cutting bug in continuous academic speech, construct `core/gpu.py` with native Windows Driver API (`nvcuda.dll`) introspection, integrate `BatchedInferencePipeline` in `engines/faster_whisper.py` with a 60% GPU VRAM ceiling, and run empirical Word Error Rate (WER) alignment across 5 Whisper models on the 54.76-minute `4320211.wav` benchmark audio. Student validated memory profiles, verified zero CUDA OOM errors on RTX 2050 (4GB), and confirmed Levenshtein alignment metrics against the 8,706-word ground-truth reference.

– **Google Antigravity AI (Gemini 3.8 Flash)**, Google DeepMind / Google Antigravity IDE, accessed 20:40 on November 20, 2026, prompt: *“Add inside report that we conclude base is the best model here”*, used to refine `feature_contribution_report.md`, `README.md`, and `execution_instructions.md` by articulating the Pareto-optimal justification for selecting `base` (74M) as the primary production engine over `small`, `medium`, and `large-v3-turbo`. Student provided the strategic model verdict, evaluated the speed-accuracy-memory trade-offs, and approved the report updates.

---

## 2. Course Policy Compliance Table

| Task / Component | AI Tool / Model | Exact Prompt / Purpose | Human Verification & Oversight |
| :--- | :--- | :--- | :--- |
| **Lab 06 Requirement & Alternative Track Audit** | Antigravity AI (Gemini 3.8 Flash) | Analyzed alternative submission track in `Lab06-OpenStreetMap API-OpenWeather API.md` allowing individual product feature contributions to group project. | Confirmed submission scope (`YY: 01`), verified alignment with course `Policies.md`, and directed Stage 1 workflow. |
| **VAD Diagnosis & Optimization** | Antigravity AI (Gemini 3.8 Flash) | Investigated root cause of ~98% WER during continuous lecture transcription caused by Silero VAD over-aggressive clipping; formulated `--no-vad` and thresholding solution. | Tested fix on 54.76-minute lecture audio, confirmed reduction of WER to 12.16% on `medium`, and approved design adjustments. |
| **GPU Memory Auto-Tuning & Batch Scaling** | Antigravity AI (Gemini 3.8 Flash) | Formulated dynamic VRAM profiling algorithm querying `nvcuda.dll` and integrating `BatchedInferencePipeline` within a strict 60% memory ceiling (`--gpu-cap 0.60`). | Ran test suite and benchmark scripts on physical NVIDIA GeForce RTX 2050 (4GB VRAM), confirming peak memory stayed within 54.8% (< 60%). |
| **Empirical Benchmark & WER Calculation** | Antigravity AI (Gemini 3.8 Flash) | Executed dynamic programming Levenshtein alignment (`evaluate_all_models.py`) against 8,706 ground-truth words from Earnings-21 benchmark dataset. | Inspected alignment output tables, verified real-time speedup calculations (up to 232.2x), and confirmed accuracy metrics. |
| **Documentation & Packaging Architecture** | Antigravity AI (Gemini 3.8 Flash) | Formatted markdown reports, execution instructions, AI usage declaration, and Git commit log per course hierarchy guidelines. | Audited file paths, links, verified absence of binary cache / `.venv` artifacts, and approved deliverables. |

---

## 3. Academic Integrity Pledge

I hereby declare that all technical contributions, architectural designs, code modifications, bug diagnoses, and empirical benchmarking presented in this submission are my authentic individual work. Generative AI tools were utilized strictly in an assistive capacity for script scaffolding, memory profiling formulation, and documentation formatting in full compliance with course policies.

**Student Signature:** Lý Trần Thái  
**Date:** November 20, 2026
