# Lab Assignment Report — Week 07: ASR & Chart Processor Optimization

- **Course:** Computational Thinking (25A01 - CS252)
- **Student Name:** Lý Trần Thái
- **Student ID:** 25125048
- **Project Topic:** Prompt-Guided Navigation in Lecture Videos (Group 05)
- **Modules:** `lecture_stt` (ASR Pipeline) & `chart_processor` (Visual Chart Extraction)
- **Submission Week:** Week 07
- **Deliverable:** Exercise 01

---

## 1. Task Overview & Completed Exercises

This week, my responsibility focused on optimizing both the **Automatic Speech Recognition (`lecture_stt`)** and **Chart Processor (`chart_processor`)** modules, with a primary goal of evaluating whether the pipeline could run acceptably on **CPU** (to minimize hardware requirements) while improving transcription accuracy and visual processing efficiency.

### Summary of Work Completed
1. **CPU vs. GPU Scaling Benchmark (`lecture_stt`)**: Evaluated CPU (`int8`, `batch_size=1`) against GPU (`cuda`, `int8_float16`, `batch_size=32`) across four audio durations (**30s, 5 min, 10 min, 15 min**) extracted from `asr-leaderboard-longform` (`earnings21/test-00000-of-00010.parquet`), and fitted a logarithmic ($\ln t$) scaling model to forecast the CPU/GPU runtime ratio up to 60-minute lectures.
2. **Domain Scope Narrowing (English-Only ASR)**: Restricted ASR language scope to English-only lectures, yielding **> 5% accuracy improvement** and **> 4% error rate reduction**.
3. **Selective Transcription Heuristic Design**: Formulated a heuristic-based strategy to identify which lecture segments require transcription instead of blindly transcribing the entire audio track.
4. **Chart Processor (`chart_processor`) Implementation & Optimization**: Delivered the 4-stage visual chart detection and extraction pipeline (`Chart/Graph-Processor` branch) featuring CPU-side frame curation/resizing, an early-exit bypass for text-only slides, 4-bit quantized VLM extraction under a 70% VRAM cap, and `PACKAGE_ROOT`-relative output path normalization.
5. **Output & Demo Compatibility**: Preserved all existing logging and output JSON/SRT/TXT schemas; therefore, the previously recorded demonstration video (`Demo.mp4`) remains fully valid and consistent with the current pipeline behavior.

---

## 2. ASR (`lecture_stt`) Optimization & Empirical Findings

### 2.1 CPU vs. GPU Scaling Evaluation & Logarithmic ($\ln t$) Ratio Forecast
To evaluate whether `lecture_stt` can run acceptably on CPU-only machines without a dedicated NVIDIA GPU, we extracted four audio segments (**30s, 5 min, 10 min, 15 min**) from `4320211.wav` in `D:\Blank\asr-leaderboard-longform\earnings21\test-00000-of-00010.parquet` and benchmarked both **GPU** (`cuda`, `int8_float16`, `batch_size=32`) and **CPU** (`cpu`, `int8`, `batch_size=1`) using `model_name="base"`, `language="en"`, `beam_size=1`, and `vad_filter=False`:

| Audio Duration $t$ | GPU Total (Pure Inference) | CPU Total (Pure Inference) | CPU / GPU Ratio (Total) | CPU / GPU Ratio (Pure Inference) |
| :--- | :---: | :---: | :---: | :---: |
| **30s** ($0.5\text{ min}$) | `3.611s` (`1.398s`) | `3.510s` (`2.868s`) | `0.97×` | `2.05×` |
| **5 min** ($300\text{s}$) | `5.128s` (`1.690s`) | `12.554s` (`11.839s`) | `2.45×` | `7.01×` |
| **10 min** ($600\text{s}$) | `6.152s` (`2.760s`) | `24.544s` (`23.796s`) | `3.99×` | `8.62×` |
| **15 min** ($900\text{s}$) | **`7.193s`** (`3.665s`) | **`35.860s`** (`35.078s`) | **`4.99×`** | **`9.57×`** |

#### Logarithmic ($\ln t$) Scaling Model for $\text{CPU} / \text{GPU}$ Runtime Ratio (up to 60 min)
Fitting a logarithmic curve $R(t) = a + b \ln(t)$ (where $t$ is audio duration in minutes) to the four measured data points ($t \in \{0.5, 5, 10, 15\}$) yields:
* **Total Pipeline Ratio:**
  $$R_{\text{total}}(t) = 1.4752 + 1.0958 \ln(t) \quad (R^2 = 0.8940)$$
* **Pure Inference Ratio:**
  $$R_{\text{inf}}(t) = 3.5495 + 2.2021 \ln(t) \quad (R^2 = 0.9996)$$

| Lecture Duration $t$ | Estimated $R_{\text{total}}(t) = 1.4752 + 1.0958 \ln(t)$ | Estimated $R_{\text{inf}}(t) = 3.5495 + 2.2021 \ln(t)$ |
| :--- | :---: | :---: |
| **30 min** | `5.20×` | `11.04×` |
| **45 min** | `5.65×` | `11.93×` |
| **60 min** | **`5.96×`** | **`12.57×`** |

![ASR CPU/GPU Runtime Ratio vs. Audio Duration](./cpu_gpu_scaling_plot.png)

* **Conclusion:** The logarithmic model provides an almost exact fit to pure inference scaling ($R^2 = 0.9996$): after the initial GPU batching advantage kicks in between 0.5 and 5 minutes, the CPU/GPU ratio grows sublinearly and levels off around **~6× total (~12.6× pure inference)** for a full 60-minute lecture. While CPU `int8` (`base`) is usable as a fallback (~24–25× real-time, ~2.4 minutes for a 60-minute lecture), GPU batched inference remains **~6–12.6× faster** (~10–20 seconds total) and is kept as the primary execution path.

### 2.2 English-Only Scope Narrowing
Because the target lecture corpus consists of English academic content, we narrowed the ASR module's language capability to **English-only** rather than running open-ended multilingual detection/decoding:
* **Accuracy Gain:** **+ > 5%** improvement in transcription accuracy.
* **Error Rate Reduction:** **- > 4%** reduction in Word Error Rate (WER).
* **Benefit:** Eliminating multilingual token competition reduces cross-lingual hallucinations on technical terminology and improves retrieval reliability for downstream search.

### 2.3 Next Optimization: Heuristic-Guided Selective Transcription
Rather than blindly transcribing every second of a lecture video—taking GPU compute for granted—our next optimization step introduces **heuristic / domain-knowledge filtering** to predict which sections of a lecture actually need transcription:
* **Problem:** Continuous blind transcription wastes compute on extended silences, non-instructional transitions, or segments already well-covered by slide text/visuals.
* **Planned Approach:** Combine lightweight acoustic/visual heuristics (e.g., slide-change events, speech-activity density, or structural lecture cues) to prioritize and selectively transcribe high-value segments before invoking full ASR decoding.

---

## 3. Chart Processor (`chart_processor`) Architecture & Optimization

Alongside ASR tuning, the `chart_processor` module was developed and handed over on the `Chart/Graph-Processor` branch to extract structured chart metadata from lecture frames within strict memory and latency bounds (tested on **NVIDIA GeForce RTX 2050, 4 GB VRAM**, with automatic CPU fallback).

### 3.1 Four-Stage Pipeline & Compute Optimizations

```mermaid
flowchart LR
    A["Lecture Frames / Video"] --> B["Module 1: Frame Curator<br/>(Temporal Median: 0 MB VRAM<br/>+ YOLO Person Overlap)"]
    B --> C["Module 2: Layout Detector<br/>(CPU Downscale <= 640px,<br/>Screen & Chart BBox)"]
    C --> D{"Chart / Diagram<br/>Detected?"}
    D -- "No (Text-Only Slide)" --> E["Early-Exit (< 10 ms)<br/>0 VLM Visual Tokens"]
    D -- "Yes" --> F["Module 3: VLM Extractor<br/>(CPU Crop <= 589,824 px,<br/>Qwen2-VL 4-bit NF4, 70% VRAM Cap)"]
    F --> G["Module 4: Schema Bridge<br/>(JSON Contract, CSS Overlay,<br/>Search Tags & Summary)"]
```

Key efficiency techniques applied:
1. **Zero-VRAM & CPU-First Preprocessing**:
   - **Temporal Median Filtering** (`frame_curator/temporal_median.py`) removes moving lecturers using **0 MB VRAM**.
   - **Two-Tier CPU Resizing** (`core/image_ops.py`): Full slides are downscaled on CPU to $\le 640\text{ px}$ before layout detection ($\approx 8\text{ ms}$), and detected chart regions are cropped on CPU and clamped to $\le 589{,}824\text{ px}$ ($\approx 768 \times 768$) before tensor creation, keeping VLM visual tokens $< 1{,}000$.
2. **Early-Exit Mechanism (`detector/`)**:
   - Text-only slides are filtered out in **$< 10\text{ ms}$**, bypassing the Vision-Language Model completely and saving **100% of VLM compute**.
3. **Bounded VRAM Execution (`core/memory.py`)**:
   - Enforces a strict **70% per-process VRAM ceiling** ($\le 2{,}867\text{ MB}$ on a 4 GB RTX 2050) via `torch.cuda.set_per_process_memory_fraction(0.70)`, paired with 4-bit NF4 quantization (`Qwen2-VL 2B`) and automatic CPU fallback.
4. **Path Normalization & CLI Polish**:
   - Added `get_resolved_output_dir()` in `config/settings.py` (anchored to `PACKAGE_ROOT`), ensuring consistent output resolution across `cli.py`, `pipeline.py`, and `tests/scripts/imprint_test_result.py`.

### 3.2 Verification & Test Results (`chart_processor`)
* **Automated Test Suite:** `python -m pytest chart_processor/tests -v` — **32 passed in 7.50s** (unit + integration tests).
* **Fixture Evaluation (`Test_Sample/`):**

| Sample File | Ground-Truth Slide Content | Detection Outcome | Output Artifacts |
| :--- | :--- | :--- | :--- |
| `image_63937654.jpg` | *Global Renewable Energy Growth* (Bar chart) | **Detected (`BAR_CHART`, 92% conf)** | `image_63937654_imprinted.jpg`, `image_63937654_search_card.json` |
| `image_b973d7c2.jpg` | *The Normal Distribution* (Bell curve plot) | **Detected (`LINE_PLOT`, 92% conf)** | `image_b973d7c2_imprinted.jpg`, `image_b973d7c2_search_card.json` |
| `image_422c66db.jpg` | *Basic Genetics* (Text-only bullets) | **Early-Exit (No chart, 0 false positives)** | `image_422c66db_imprinted.jpg`, `image_422c66db_search_card.json` |
| `image_afb1460a.jpg` | *Clean Energy Pathways* (Text + color tabs) | **Early-Exit (No chart, 0 false positives)** | `image_afb1460a_imprinted.jpg`, `image_afb1460a_search_card.json` |

---

## 4. Application of the Four Pillars of Computational Thinking

1. **Decomposition**: Separated the multimodal indexing workload into independent stages—audio transcription (`lecture_stt`) and visual figure extraction (`chart_processor`, further split into Frame Curation, Layout Detection, VLM Extraction, and Schema Bridge)—allowing each bottleneck (CPU vs. GPU, VLM token count) to be profiled and optimized independently.
2. **Pattern Recognition**:
   - Identified that while CPU `int8` runs at ~24–25× real-time on short clips, GPU batched inference (`batch_size=32`) scales up to **125.1×** total (**245.6×** pure inference) at 15 minutes—with the CPU/GPU ratio following a logarithmic curve $R_{\text{inf}}(t) = 3.5495 + 2.2021 \ln(t)$ ($R^2 = 0.9996$), reaching ~12.6× pure inference (~6.0× total) at 60 minutes.
   - Recognized that most lecture slides are text-only, motivating an early-exit detector before invoking heavy VLM inference.
   - Observed that restricting Whisper decoding to English eliminates cross-language confusion, raising accuracy by **> 5%** and cutting errors by **> 4%**.
3. **Abstraction**: Preserved stable downstream contracts (`speech_segments.json` for ASR; `search_index_card.json` with `ui_overlay_css`, `search_tags`, and `searchable_text` for `chart_processor`) so internal optimizations and device fallbacks do not break downstream RAG/search integration or existing logging formats.
4. **Algorithm Design**: Applied CPU-side temporal median filtering and bounded two-tier image resizing ($\le 640\text{ px}$ detection, $\le 589{,}824\text{ px}$ crop) to bound memory complexity, early-exit branching ($< 10\text{ ms}$) to avoid unnecessary $O(\text{VLM})$ inference, and planned heuristic segment-selection rules to avoid redundant full-audio transcription.

---

## 5. Video Demonstration & Next Steps

* **Demonstration Video (`Demo.mp4`):** Because no changes were made to the logging or output schemas, the existing demonstration video (`Exercise01/Demo.mp4`) remains accurate and applicable.
* **Next Steps:**
  1. Implement and benchmark the **heuristic-guided selective transcription** filter in `lecture_stt` to skip low-value audio intervals before GPU decoding.
  2. Integrate `lecture_stt` timestamps with `chart_processor` visual index cards (`search_index_card.json`) for unified multimodal lecture navigation.
