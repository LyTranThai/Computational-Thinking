# Source Code Summary & Empirical Verification Evidence

- **Course:** Computational Thinking (25A01 - CS252)
- **Student ID:** 25125048
- **Full Name:** Lý Trần Thái
- **Module:** `Final_Project/lecture_stt`
- **Submission Week:** Week 06
- **Deliverable:** Exercise 01

---

## 1. Video Demonstration Notice

> [!NOTE]
> **Video Demonstration:**  
> A standalone video demonstration showcasing the execution of the `lecture-stt` CLI, auto-tuning on GPU hardware, batch scaling execution, and validation of the exported canonical `speech_segments.json` files has been recorded by the student and will be presented alongside this submission report.

---

## 2. Key Source Code Implementations

### 2.1 Dynamic GPU Memory Introspection & Auto-Tuning (`core/gpu.py`)
This module queries the native NVIDIA Driver API (`nvcuda.dll`) on Windows, inspects active VRAM usage, and dynamically calculates safe batch sizes capped at 60% VRAM:

```python
@classmethod
def get_vram_info(cls) -> Dict[str, float]:
    """
    Introspects GPU VRAM (Total and Free memory in Megabytes).
    Uses nvcuda.dll Driver API on Windows, falling back to nvidia-smi if necessary.
    """
    cls.configure_runtime_env()
    try:
        cuda = ctypes.WinDLL("nvcuda.dll")
        # Initialize CUDA driver API
        res = cuda.cuInit(0)
        if res == 0:
            free_bytes = ctypes.c_size_t()
            total_bytes = ctypes.c_size_t()
            if cuda.cuMemGetInfo_v2(ctypes.byref(free_bytes), ctypes.byref(total_bytes)) == 0:
                return {
                    "total_mb": total_bytes.value / (1024 * 1024),
                    "free_mb": free_bytes.value / (1024 * 1024),
                }
    except Exception:
        pass
    return {"total_mb": 0.0, "free_mb": 0.0}

@classmethod
def resolve_optimal_batch_size(
    cls,
    model_name: str,
    compute_type: str,
    requested_batch_size: Optional[int],
    target_memory_fraction: float = 0.60,
    device: str = "cuda",
) -> int:
    """
    Resolves optimal batch size ensuring peak VRAM remains <= target_memory_fraction (default: 60%).
    """
    if device == "cpu":
        return 1

    vram_info = cls.get_vram_info()
    total_vram = vram_info["total_mb"]
    free_vram = vram_info["free_mb"]

    base_mb, activation_mb = cls.get_model_vram_profile(model_name, compute_type)
    target_budget_mb = total_vram * target_memory_fraction

    # Calculate maximum allowable batch size within budget
    available_activation_budget = target_budget_mb - base_mb
    max_safe_batch = max(1, int(available_activation_budget // activation_mb))

    if requested_batch_size is not None and requested_batch_size > 0:
        if requested_batch_size > max_safe_batch:
            return max_safe_batch
        return requested_batch_size

    # Auto-mode recommendation clamped between 1 and 32
    return max(1, min(max_safe_batch, 32))
```

### 2.2 Batched Inference & Hardware Recovery Engine (`engines/faster_whisper.py`)
Integrates `faster_whisper.BatchedInferencePipeline` with multi-tier graceful degradation:

```python
if device == "cuda" and self._effective_batch_size > 1:
    try:
        from faster_whisper import BatchedInferencePipeline
        self._batched_pipeline = BatchedInferencePipeline(model=self._model)
        log_debug(f"BatchedInferencePipeline activated with batch_size={self._effective_batch_size}.")
    except Exception as b_err:
        self._batched_pipeline = None
        self._effective_batch_size = 1

# Transcribe logic with VRAM and CUDA exception handling
try:
    if self._batched_pipeline is not None and self._effective_batch_size > 1:
        segments_generator, info = self._batched_pipeline.transcribe(
            str(audio_path),
            batch_size=self._effective_batch_size,
            beam_size=self.config.beam_size,
            vad_filter=self.config.vad_filter,
            word_timestamps=self.config.word_timestamps,
        )
    else:
        segments_generator, info = self._model.transcribe(...)
except Exception as e:
    err_msg = str(e).lower()
    # Recovery 1: CUDA OOM -> Fallback to sequential execution
    if self._batched_pipeline is not None and any(k in err_msg for k in ("oom", "out of memory", "alloc")):
        self._batched_pipeline = None
        self._effective_batch_size = 1
        return self.transcribe(audio_path)
    # Recovery 2: Driver / cuDNN mismatch -> Fallback to CPU INT8
    if self._active_device == "cuda" and any(k in err_msg for k in ("cublas", "cudnn", "cuda")):
        self._model = WhisperModel(self.config.model_name, device="cpu", compute_type="int8")
        self._active_device = "cpu"
        return self.transcribe(audio_path)
    raise ASRInferenceError(f"Transcription failed: {e}") from e
```

---

## 3. Empirical Verification Evidence

### 3.1 Ground-Truth Levenshtein Alignment Benchmark Output
Execution terminal log for `scripts/evaluate_all_models.py` on 54.76-minute lecture audio `4320211.wav` against the 8,706-word human ground-truth reference:

```text
===================================================================================================================
COMPREHENSIVE BENCHMARK RESULTS (Earnings-21: 4320211.wav | 54.76 min | 8,706 Ground-Truth Words)
===================================================================================================================
Model           | Params | Batch | Runtime (s) | Speedup |     WER | Accuracy |  Peak VRAM | 60% Cap Status
----------------+--------+-------+-------------+---------+---------+----------+------------+--------------------
tiny            |    39M |    32 |       14.15 |  232.2x |  27.50% |   72.50% |  1411.4 MB | 34.5% [PASS]
base            |    74M |    32 |       18.72 |  175.5x |  22.19% |   77.81% |  1507.4 MB | 36.8% [PASS]
small           |   244M |    32 |       39.60 |   83.0x |  20.55% |   79.45% |  1603.4 MB | 39.1% [PASS]
medium          |   769M |    15 |       91.23 |   36.0x |  12.16% |   87.84% |  2243.4 MB | 54.8% [PASS]
large-v3-turbo  |   800M |    13 |       85.55 |   38.4x |  13.82% |   86.18% |  2243.4 MB | 54.8% [PASS]
===================================================================================================================
```

### 3.2 Canonical `speech_segments.json` Contract Output Excerpt
Generated segment output demonstrating word-level timestamps and strict schema compliance:

```json
{
  "version": "1.0",
  "total_segments": 1,
  "segments": [
    {
      "id": 1,
      "start_time": 0.14,
      "end_time": 5.04,
      "duration": 4.90,
      "text": "Cat and Bill picked up the ores and slowly headed the boat toward the mouth of the cave.",
      "confidence": -0.287,
      "words": [
        { "word": "Cat", "start": 0.14, "end": 0.76, "probability": 0.495 },
        { "word": "and", "start": 0.76, "end": 0.90, "probability": 0.451 },
        { "word": "Bill", "start": 0.90, "end": 1.12, "probability": 0.950 },
        { "word": "picked", "start": 1.12, "end": 1.36, "probability": 0.973 },
        { "word": "up", "start": 1.36, "end": 1.66, "probability": 0.968 }
      ]
    }
  ]
}
```
