# Execution & Reproduction Instructions: `lecture_stt` Pipeline

- **Course:** Computational Thinking (25A01 - CS252)
- **Student ID:** 25125048
- **Full Name:** Lý Trần Thái
- **Module:** `Final_Project/lecture_stt`
- **Submission Week:** Week 06
- **Deliverable:** Exercise 01

---

## 1. System Requirements & Prerequisites

### 1.1 Python Runtime
* **Python Version:** **Python 3.11.9** (64-bit).
  > [!IMPORTANT]
  > Python 3.14 is currently incompatible with pre-built CTranslate2 and PyAV binary wheels. Use the dedicated Python 3.11 virtual environment located at `Final_Project/lecture_stt/.venv/`.

### 1.2 System Dependencies
* **FFmpeg & FFprobe:** Required for audio extraction and media stream inspection.
  - Windows Winget package: `Gyan.FFmpeg` (version 9.0.2).
  - Ensure `ffmpeg` and `ffprobe` are accessible in the terminal `$PATH`.

---

## 2. Installation & Virtual Environment Setup

Open PowerShell and navigate to the `lecture_stt` directory:

```powershell
# Navigate to the lecture_stt project directory
cd C:\Users\Admin\Desktop\CS_Comp\Final_Project\lecture_stt

# Activate the Python 3.11 virtual environment
.\.venv\Scripts\Activate.ps1

# Install the package in editable mode with CLI entrypoint
pip install -e .
```

Verify that the CLI command is registered:
```powershell
lecture-stt --help
```

---

## 3. CLI Command Execution Recipes

### 3.1 Optimal Production Default (Recommended Recipe: `base`)
Concluded as the best overall model (175.5x real-time speedup, 77.81% accuracy, only 36.8% VRAM). Transcribes continuous lecture media with `--no-vad` and auto-tuned batch scaling:

```powershell
lecture-stt -f path/to/lecture.mp4 -o ./output -m base --compute-type int8_float16 --no-vad --gpu-cap 0.60
```

### 3.2 Maximum Precision Academic Mode (`medium` / `large-v3-turbo`)
For scenarios demanding maximum lexical precision (86–88% accuracy) where longer runtimes are acceptable:

```powershell
lecture-stt -f path/to/lecture.mp4 -o ./output -m medium --compute-type int8_float16 --no-vad --gpu-cap 0.60
```

### 3.3 Ultra-Fast Ingestion Mode (232x Real-Time Speedup: `tiny`)
Uses the lightweight `tiny` model with greedy decoding (`beam_size=1`) and batch size 32 for instantaneous indexing:

```powershell
lecture-stt -f path/to/lecture.mp4 -o ./output -m tiny --beam-size 1 --no-vad
```

### 3.4 Strict Academic Lecture Mode (Strict Container Validation)
Enforces a 10m–180m duration check, 2GB file limit, and valid video stream metadata:

```powershell
lecture-stt -f path/to/lecture.mp4 -o ./output --strict -m base --no-vad
```

### 3.5 Instant Dry-Run / CI Mode (Zero GPU Weights)
Verifies pipeline orchestration, audio extraction, and multi-format exporters without downloading or loading neural network weights:

```powershell
lecture-stt -f path/to/test.wav -o ./output -m mock
```

---

## 4. Running the Test Suite & Verification Scripts

### 4.1 Unit & Integration Tests
Run all unit tests covering Domain Entities, Container Validators, Pipeline Orchestration, and GPU Memory Auto-Tuning:

```powershell
python -m unittest discover -s tests -v
```

Expected Output:
```text
test_config_batch_and_cap_defaults (test_gpu_batching.TestGPUBatching) ... ok
test_config_batch_normalization (test_gpu_batching.TestGPUBatching) ... ok
test_vram_info_query (test_gpu_batching.TestGPUBatching) ... ok
test_batch_resolution_cuda_auto (test_gpu_batching.TestGPUBatching) ... ok
...
Ran 12 tests in 1.482s
OK
```

### 4.2 Batch Scaling & GPU Memory Cap Verification Benchmark
Execute the automated benchmark comparing sequential vs. auto-tuned batched inference:

```powershell
python scripts/benchmark_batch_scaling.py --models tiny small large-v3-turbo
```

### 4.3 Ground-Truth Levenshtein Accuracy Evaluation
Evaluate Word Error Rate (WER) and word accuracy against the official human ground-truth reference:

```powershell
python scripts/evaluate_all_models.py
```
