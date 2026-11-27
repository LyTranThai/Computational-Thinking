# Git Commit Log: Week 06

- **Course:** Computational Thinking (25A01 - CS252)
- **Student ID:** 25125048
- **Full Name:** Lý Trần Thái
- **Repository:** `CS_Comp/Final_Project` (Feature Branch: `Reasearh_on_ASR` / `feature/stt-pipeline`)
- **Period:** November 11, 2026 – November 20, 2026

---

## 1. Git Commit History (Week 06)

commit e049fa81a8c27a22c5122c9ecf1627bcc61be74e (HEAD -> Reasearh_on_ASR, origin/Reasearh_on_ASR)
Author: LyTranThai <lytranthai1234@gmail.com>
Date:   Fri Nov 20 21:00:04 2026 +0700

    More use on GPU

commit aa1ae2f7b8f132adc5505b83425c884e590bdfef
Author: LyTranThai <lytranthai1234@gmail.com>
Date:   Mon Nov 16 18:37:13 2026 +0700

    ASR

## 2. Active Engineering Updates (November 20, 2026)

The following core modules were developed, tested, and optimized for batch throughput and GPU memory capping:

* `src/lecture_stt/cli.py`: Added `--batch-size` (`-b`) and `--gpu-cap` arguments.
* `src/lecture_stt/config.py`: Integrated batch normalization, 128 batch ceiling validation, and `gpu_memory_cap` range verification $[0.10, 0.95]$.
* `src/lecture_stt/core/gpu.py`: Added `get_vram_info()` via `nvcuda.dll` and `resolve_optimal_batch_size()` targeting a 60% memory ceiling.
* `src/lecture_stt/engines/faster_whisper.py`: Integrated `faster_whisper.BatchedInferencePipeline` with dynamic batch allocation and OOM fallback.
* `scripts/benchmark_batch_scaling.py`: Automated batch scaling and VRAM cap verification harness.
* `scripts/evaluate_all_models.py`: Ground-truth Levenshtein alignment evaluating WER across 5 models.
* `tests/test_gpu_batching.py`: Unit tests validating config normalization, VRAM queries, and batch clamping.
