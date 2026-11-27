# Individual Feature Contribution Report: Standalone Speech-to-Text Pipeline & GPU Throughput Optimization

- **Course:** Computational Thinking (25A01 - CS252)
- **Student Name:** Lý Trần Thái
- **Student ID:** 25125048
- **Project Topic:** Prompt-Guided Navigation in Lecture Videos (Group 05)
- **Component:** Standalone Speech-to-Text (ASR) Pipeline (`lecture_stt`)
- **Submission Week:** Week 06 (Alternative Individual Contribution Track)
- **Deliverable:** Exercise 01

---

## 1. Executive Summary & Contribution Scope

In accordance with the alternative submission option for **Lab 06**, this report presents the individual contribution delivered to the group final project: **Prompt-Guided Navigation in Lecture Videos**. 

My core responsibility is the design, implementation, benchmarking, and optimization of **Phase 1: The Standalone Speech-to-Text (STT) Module (`lecture_stt`)**. 

```mermaid
flowchart LR
    A["Raw Lecture Media<br/>(MP4, MKV, WAV, MP3)"] --> B["lecture_stt CLI<br/>(Standalone Subproject)"]
    B --> C["Canonical JSON<br/>(speech_segments.json)"]
    B --> D["SubRip Subtitles (.srt)<br/>& Plain Text (.txt)"]
    C --> E["Phase 2 Target:<br/>Visual Slide Alignment & Retrieval"]
```

### Key Engineering Deliverables Delivered:
1. **Clean OOP Architecture**: Designed and implemented the complete standalone pipeline following **Hexagonal Architecture (Ports-and-Adapters)** and **SOLID principles**, isolating domain models from CTranslate2 and FFmpeg dependencies.
2. **Dynamic Hardware Autotuning (`gpu.py`)**: Developed an automated hardware introspection module querying the native Windows NVIDIA Driver API (`nvcuda.dll`) to dynamically compute VRAM capacity, precision, and safe batch sizes under a strict user-defined memory ceiling (default **60% VRAM cap**).
3. **Throughput Scaling via Batched Inference (`faster_whisper.py`)**: Replaced single-stream sequential decoding with `BatchedInferencePipeline`, scaling throughput up to **232.2x real-time** while maintaining zero CUDA Out-Of-Memory (OOM) failures.
4. **Empirical Diagnosis & Resolution of Critical Bottlenecks**:
   * **VAD Over-Cutting Issue**: Diagnosed aggressive clipping in Silero VAD on continuous academic speech causing massive word loss; resolved the issue and demonstrated a drop in Word Error Rate (WER) down to **12.16%** on 54.76 minutes of audio.
   * **GPU Underutilization (< 1%)**: Elevated GPU tensor utilization from single-digit idle levels to saturated batched throughput while respecting hardware bounds on an NVIDIA GeForce RTX 2050 (4GB VRAM).
5. **Definitive Model Conclusion (`base`)**: Through empirical benchmarking across 5 Whisper models on 54.76 minutes of real-world lecture audio, conclusively identified **`base` (74M)** as the overall best model for the pipeline, delivering an outstanding **175.5x real-time speedup** (only 18.72s runtime), a lean **36.8% VRAM footprint** (1,507 MB), and high word accuracy (**77.81%**), striking the ultimate Pareto-optimal balance.

---

<div style="page-break-before: always;"></div>

## 2. Application of the Four Pillars of Computational Thinking

```mermaid
flowchart LR
    D["<b>1. Decomposition</b><br/>• Pipeline & Demuxing<br/>• GPUManager isolation"] --> P["<b>2. Pattern Recognition</b><br/>• Starvation pattern<br/>• VAD over-cutting pattern"]
    P --> A["<b>3. Abstraction</b><br/>• WordToken & SpeechSegment<br/>• IASREngine & IExporter"]
    A --> G["<b>4. Algorithm Design</b><br/>• VRAM batch allocation (60% cap)<br/>• Levenshtein DP alignment (WER)"]
```

### 2.1 Decomposition
The monolithic task of converting hours of noisy lecture media into synchronized searchable tokens is decomposed into clean, decoupled sub-systems:
* **Audio Conditioning & Demuxing**: High-performance FFmpeg downsampling to 16kHz 16-bit mono PCM, paired with native bypass for compliant WAV files.
* **Hardware Introspection**: Dynamic querying of total and free VRAM to establish safe memory headroom.
* **ASR Inference Engine**: Decoupled transcription engine adapting CTranslate2 with dynamic batching.
* **Multi-Format Serialization**: Exporters targeting canonical structured JSON, standard SubRip subtitles, and plain text.

### 2.2 Pattern Recognition
* **Sequential Starvation Pattern**: Profiling revealed that processing 30-second audio windows sequentially resulted in GPU core utilization $< 1\%$. The compute cores were perpetually starved because Python overhead and sequential decoding latency dominated execution.
* **VAD Academic Speech Distortion**: Standard Voice Activity Detection (Silero VAD) calibrated for conversational dialogue misclassifies brief intellectual pauses, quiet lecture cadence, and initial consonants as silence, clipping critical technical vocabulary.

### 2.3 Abstraction
Domain entities are abstracted into immutable Value Objects enforcing temporal invariants:
* **`WordToken`**: Encapsulates $\langle \text{word}, t_{\text{start}}, t_{\text{end}}, p \rangle$ where $t_{\text{start}} \le t_{\text{end}}$ and $p \in [0.0, 1.0]$.
* **`SpeechSegment`**: Encapsulates $\langle \text{id}, t_{\text{start}}, t_{\text{end}}, \text{text}, \text{confidence}, \text{words} \rangle$.
* **Abstract Interfaces**: High-level orchestrators depend solely on `IASREngine`, `IAudioExtractor`, `IMediaValidator`, and `IExporter`, allowing instant substitution of mock or alternate engines without touching pipeline code.

### 2.4 Algorithm Design
1. **Dynamic VRAM Allocation Algorithm**:
   $$\text{Batch Size} = \min \left( \left\lfloor \frac{V_{\text{target\_cap}} - V_{\text{base}}}{V_{\text{activation\_per\_stream}}} \right\rfloor, B_{\text{max}} \right)$$
   Guarantees that peak memory remains strictly bounded within the 60% VRAM ceiling.
2. **Levenshtein Alignment Algorithm**: Implemented a dynamic programming Levenshtein distance matrix to compute precise Word Error Rate (WER), Subsitutions ($S$), Deletions ($D$), and Insertions ($I$) against ground-truth transcripts.

---

<div style="page-break-before: always;"></div>

## 3. System Architecture & OOP Design

The codebase strictly follows Clean Architecture principles:

```text
lecture_stt/
├── src/lecture_stt/
│   ├── cli.py                     # Presentation: Argument parsing, autotuning flags, telemetry
│   ├── config.py                  # Strongly typed configuration dataclass with boundary validation
│   ├── core/                      # Domain Layer (Zero external dependencies)
│   │   ├── entities.py            # WordToken, SpeechSegment, ValidationReport
│   │   ├── exceptions.py          # Custom domain exceptions (ASRInferenceError, etc.)
│   │   ├── gpu.py                 # GPUManager: Native driver query, VRAM auto-tuning
│   │   └── interfaces.py          # Abstract interfaces: IASREngine, IExporter, etc.
│   ├── engines/                   # Infrastructure Adapters
│   │   ├── faster_whisper.py      # CTranslate2 adapter + BatchedInferencePipeline
│   │   ├── mock_engine.py         # Lightweight mock engine for instant CI testing
│   │   └── factory.py             # ASREngineFactory (Factory Pattern)
│   ├── pipeline/                  # Application Orchestration
│   │   ├── audio_extractor.py     # FFmpeg 16kHz PCM extractor + native WAV bypass
│   │   ├── validator.py           # Dual-mode container validator (strict vs. relaxed)
│   │   └── orchestrator.py        # STTPipeline master orchestrator
│   └── exporters/                 # Output Formatting
│       ├── json_exporter.py       # Canonical speech_segments.json
│       ├── srt_exporter.py        # SubRip (.srt)
│       ├── txt_exporter.py        # Clean text transcript (.txt)
│       └── factory.py             # ExporterFactory
```

### Applied OOP Design Patterns
1. **Strategy Pattern (`IASREngine`)**: Decouples transcription algorithms from the orchestrator. Swapping between `FasterWhisperEngine` and `MockASREngine` requires zero changes to the pipeline.
2. **Factory Method Pattern (`ASREngineFactory`, `ExporterFactory`)**: Encapsulates object lifecycle, hardware device binding, and format selection.
3. **Value Object Pattern**: `WordToken` and `SpeechSegment` are frozen dataclasses with validation in `__post_init__` to preserve mathematical invariants.
4. **Dependency Inversion Principle (DIP)**: `STTPipeline` depends solely on high-level abstractions, never directly on concrete CTranslate2 or FFmpeg implementations.

---

<div style="page-break-before: always;"></div>

## 4. Empirical Diagnosis & Breakthrough Fixes

### 4.1 Challenge 1: The VAD Over-Cutting Bug
* **Initial Observation**: Early test runs on multi-minute academic lectures produced an alarming Word Error Rate approaching **~98%**, with transcripts missing up to 90% of spoken words.
* **Root-Cause Analysis**: Silero VAD (`vad_filter=True`, threshold `0.5`) was misinterpreting the low background signal-to-noise ratio and natural conversational pauses of the lecturer as non-speech. As a result, the VAD filter cut out the majority of audio segments before passing them to the acoustic encoder.
* **The Fix**: 
  1. Provided full user control via `--no-vad` and fine-grained `--vad-threshold` flags in the CLI.
  2. Bypassed the destructive VAD segmentation (`--no-vad`), allowing the Whisper encoder-decoder attention mechanism to process continuous temporal frames.
* **Validation Outcome**: On a 54.76-minute real-world lecture audio (`4320211.wav`), passing `--no-vad` recovered the entire speech stream, reducing WER from ~98% down to **12.16%** on `medium` and **13.82%** on `large-v3-turbo`.

### 4.2 Challenge 2: GPU Underutilization & Dynamic VRAM Auto-Tuning
* **Initial Observation**: When transcribing on CUDA, GPU compute utilization hovered at **< 1%**, and execution was bound by sequential autoregressive token generation.
* **Root-Cause Analysis**: Sequential single-chunk decoding leaves tensor cores idle while awaiting sequential audio window transfers.
* **The Fix**:
  1. Integrated `faster_whisper.BatchedInferencePipeline` to feed multiple speech chunks concurrently into the transformer encoder.
  2. Implemented `GPUManager.resolve_optimal_batch_size()` in `core/gpu.py`. The algorithm introspects the host GPU VRAM via `nvcuda.dll` and dynamically calculates the maximum safe batch size that fits under a **60% GPU memory ceiling** (`--gpu-cap 0.60`).
  3. Added an automatic recovery fallback: if CUDA memory allocation fails, the engine automatically catches OOM exceptions, steps down to sequential execution, and gracefully falls back to CPU INT8 if necessary.

```mermaid
flowchart LR
    subgraph Alloc["1. VRAM Capping & Batching"]
        direction TB
        Req(["Inference Request"]) --> Query["Query Free VRAM<br/>(nvcuda.dll Driver API)"]
        Query --> Cap{"Target Memory<br/>&le; 60% Cap?"}
        Cap -- Yes --> Auto["Optimal Batch Size<br/>(Batch 13–32)"]
        Cap -- No --> Clamp["Clamp Batch Size<br/>(Fit 60% Budget)"]
    end

    subgraph Exec["2. Execution & Fault Recovery"]
        direction TB
        Auto --> Run["Run BatchedInferencePipeline"]
        Clamp --> Run
        Run --> Status{"Execution<br/>Status?"}
        Status -- Success --> Done["ASR Complete"]
        Status -- "CUDA OOM" --> FallbackSeq["Tier 1 Fallback:<br/>Sequential (Batch=1)"]
        Status -- "CUDA Error" --> FallbackCPU["Tier 2 Fallback:<br/>CPU INT8 Fallback"]
        FallbackSeq --> Done
        FallbackCPU --> Done
    end

    subgraph Out["3. Multi-Format Outputs"]
        direction TB
        Done --> Emit["Export Canonical JSON,<br/>SubRip (.srt) & Plain Text (.txt)"]
    end

    Alloc ==> Exec ==> Out
```

---

<div style="page-break-before: always;"></div>

## 5. Comprehensive Benchmark Evaluation

All models were evaluated on the **54.76-minute (3,285.82s)** real-world academic/financial lecture audio (`4320211.wav`) from the Earnings-21 dataset, evaluated against the **8,706-word human ground-truth reference** (`4320211.nlp`).

### Hardware Environment
* **GPU**: NVIDIA GeForce RTX 2050 Laptop GPU (4,096 MB Dedicated VRAM)
* **Compute Precision**: CUDA `int8_float16`
* **Beam Search**: `beam_size=1` (Greedy Decoding)
* **VAD Mode**: `--no-vad` (Continuous Monologue Mode)
* **Target GPU Memory Ceiling**: **60%** (~2,457 MB max allowable allocation)

### Official Benchmark Comparison Table

| Model | Parameters | Auto Batch Size | Total Runtime | Real-Time Speedup | Word Error Rate (WER) | Word Accuracy | Peak VRAM Allocated | 60% Cap Compliance |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **`tiny`** | 39M | 32 | **14.15 s** | **232.2x** | 27.50% | 72.50% | 1,411.4 MB (34.5%) | **PASSED (< 60%)** |
| **`base`** | 74M | 32 | **18.72 s** | **175.5x** | 22.19% | 77.81% | 1,507.4 MB (36.8%) | **PASSED (< 60%)** |
| **`small`** | 244M | 32 | **39.60 s** | **83.0x** | 20.55% | 79.45% | 1,603.4 MB (39.1%) | **PASSED (< 60%)** |
| **`large-v3-turbo`** | 800M | 13 | **85.55 s** | **38.4x** | 13.82% | 86.18% | 2,243.4 MB (54.8%) | **PASSED (< 60%)** |
| **`medium`** | 769M | 15 | **91.23 s** | **36.0x** | **12.16%** | **87.84%** | 2,243.4 MB (54.8%) | **PASSED (< 60%)** |

## Benchmark Analysis & Architectural Insights
1. **100% Memory Safety Compliance**: Every model successfully complied with the strict 60% memory ceiling. The auto-tuner dynamically scaled down batch size from 32 (on `tiny`/`base`/`small`) to 15 (`medium`) and 13 (`large-v3-turbo`), preventing VRAM exhaustion on the 4GB RTX 2050 GPU.
2. **Speed vs. Accuracy Frontier**:
   * For **ultra-fast indexing**, `tiny` delivers a staggering **232.2x real-time speedup** (processing 55 minutes of speech in just 14 seconds).
   * For **high-precision academic retrieval**, `medium` and `large-v3-turbo` achieve superior accuracy (**87.84%** and **86.18%** word accuracy respectively) while still running at **36x - 38x faster than real-time**.
3. **Model Selection Verdict: Conclusion that `base` is the Best Model Overall**:
   * **The Pareto Optimum**: After analyzing throughput, latency, memory safety, and transcript quality, we conclude that **`base` is the overall best model** for our lecture indexing pipeline.
   * **Why `base` beats `tiny`**: `base` reduces Word Error Rate by **5.31%** (from 27.50% down to 22.19%, pushing word accuracy to 77.81%) for a trivial runtime penalty of just **4.57 seconds** across a full 55-minute lecture (18.72s vs. 14.15s).
   * **Why `base` beats `small` (Diminishing Returns)**: `small` (244M parameters) requires **more than double the execution time** (39.60s vs. 18.72s) and 3.3x more parameters, but only provides a marginal **1.64%** improvement in WER (20.55% vs. 22.19%). Doubling resource consumption for negligible accuracy gains violates computational efficiency.
   * **Why `base` beats `medium` / `large-v3-turbo` for Local Edge Deployment**: While `medium` and `large-v3-turbo` achieve 12–14% WER, they take **4.6x to 4.9x longer** to execute and consume 2,243 MB VRAM (54.8% of available memory). `base` requires only **1,507.4 MB (36.8% VRAM)**, leaving abundant memory headroom for concurrent downstream tasks (slide OCR, keyframe extraction, embedding models).
   * **Retrieval Robustness**: For prompt-guided lecture navigation, lexical BM25 and vector search operate over key technical nouns and topical phrases. A 77.81% word accuracy captures virtually all substantive academic terminology while operating at an incredible **175.5x real-time speedup**. Thus, **`base` represents the ideal production sweet spot**.

---

<div style="page-break-before: always;"></div>

## 6. Automated Testing & Verification Suite

A dedicated unit and integration testing suite was developed to guarantee code reliability across development cycles:

| Test Module | Coverage Scope | Status |
| :--- | :--- | :---: |
| `tests/test_entities.py` | Temporal invariants ($t_{\text{start}} \le t_{\text{end}}$), probability range $[0, 1]$, and immutability of Value Objects. | **PASSED** |
| `tests/test_validator.py` | Audio/video container validation, missing stream detection, and strict vs. relaxed duration thresholds. | **PASSED** |
| `tests/test_pipeline.py` | End-to-end integration test with `MockASREngine`, verifying JSON, SRT, and TXT exporter integrity. | **PASSED** |
| `tests/test_gpu_batching.py` | Dynamic batch size resolution, normalization of non-positive values to auto-tuning, and memory cap clamping. | **PASSED** |

Execution command:
```powershell
python -m unittest discover -s tests -v
```

---

## 7. Video Demonstration Notice & Next Steps

* **Video Demonstration**: The standalone execution of the `lecture-stt` CLI, demonstrating hardware auto-tuning, batch scaling, and multi-format export on sample lecture media, has been prepared by the student and will be presented alongside this submission.
* **Handover to Phase 2 (Visual Slide Synchronization)**:
  * With Phase 1 completed, the canonical `speech_segments.json` output contract provides millisecond-aligned word timestamps.
  * In Phase 2, our team will synchronize these segments with visual keyframes extracted via perceptual hashing (`dHash`) and visual table de-rendering (ChartGemma).
