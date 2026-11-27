# Git Commit Log: Week 06

- **Course:** Computational Thinking (25A01 - CS252)
- **Student ID:** 25125048
- **Full Name:** Lý Trần Thái
- **Repository:** `CS_Comp/Final_Project` (Feature Branch: `Reasearh_on_ASR` / `feature/stt-pipeline`)
- **Period:** November 11, 2026 – November 20, 2026

---

## 1. Git Commit History (Week 06)

```text
* commit aa1ae2f7b8f132adc5505b83425c884e590bdfef
  Author: LyTranThai <lytranthai1234@gmail.com>
  Date:   Mon Nov 16 18:37:13 2026 +0700
  
      ASR
  
   lecture_stt/output/The rise and fall of the Lakota Empire - Pekka Hämäläinen.json |  5754 +++
   lecture_stt/output/The rise and fall of the Lakota Empire - Pekka Hämäläinen.srt  |   299 +
   lecture_stt/output/The rise and fall of the Lakota Empire - Pekka Hämäläinen.txt  |   149 +
   lecture_stt/output/benchmark/calibrated_synthetic_lecture.wav                     |   Bin 0 -> 480044 bytes
   lecture_stt/output/benchmark/lecture_30min.wav                                     |   Bin 0 -> 57600044 bytes
   lecture_stt/output/benchmark/mode_greedy/calibrated_synthetic_lecture.json       |     5 +
   lecture_stt/output/benchmark/mode_greedy/calibrated_synthetic_lecture.txt        |     1 +
   lecture_stt/output/benchmark/mode_mock/calibrated_synthetic_lecture.json         |   174 +
   lecture_stt/output/benchmark/mode_mock/calibrated_synthetic_lecture.srt          |    11 +
   lecture_stt/output/benchmark/mode_mock/calibrated_synthetic_lecture.txt          |     5 +
   lecture_stt/output/benchmark/mode_no_vad/calibrated_synthetic_lecture.json       |     5 +
   lecture_stt/output/benchmark/mode_no_vad/calibrated_synthetic_lecture.txt        |     1 +
   lecture_stt/output/benchmark/mode_no_words/calibrated_synthetic_lecture.txt      |     1 +
   lecture_stt/output/benchmark/run_30min_result/lecture_30min.json                  | 15910 +++++++
   lecture_stt/output/benchmark/run_30min_result/lecture_30min.srt                   |  1383 +
   lecture_stt/output/benchmark/run_30min_result/lecture_30min.txt                   |   691 +
   lecture_stt/output/cli_experiments/setting_02/earnings21_4330115.json             | 41090 +++++++++++++++++
   lecture_stt/output/cli_experiments/setting_02/earnings21_4330115.srt              |  1111 +
   lecture_stt/output/cli_experiments/setting_02/earnings21_4330115.txt              |   555 +
   lecture_stt/output/cli_experiments/setting_03/earnings21_4330115.json             |  3894 ++
   lecture_stt/output/cli_experiments/setting_03/earnings21_4330115.srt              |  1727 +
   lecture_stt/output/cli_experiments/setting_03/earnings21_4330115.txt              |   863 +
   lecture_stt/output/cli_experiments/setting_04/earnings21_4330115.json             | 43196 +++++++++++++++++
   lecture_stt/output/cli_experiments/setting_04/earnings21_4330115.srt              |  1711 +
   lecture_stt/output/cli_experiments/setting_04/earnings21_4330115.txt              |   855 +
   lecture_stt/output/cli_experiments/setting_05/earnings21_4330115.json             | 42350 +++++++++++++++++
   lecture_stt/output/cli_experiments/setting_05/earnings21_4330115.srt              |  1351 +
   lecture_stt/output/cli_experiments/setting_05/earnings21_4330115.txt              |   675 +
   lecture_stt/output/cli_experiments/setting_06/earnings21_4330115.json             | 43152 +++++++++++++++++
   lecture_stt/output/cli_experiments/setting_06/earnings21_4330115.srt              |  1703 +
   lecture_stt/output/cli_experiments/setting_06/earnings21_4330115.txt              |   851 +
   lecture_stt/output/cli_experiments/setting_07/earnings21_4330115.json             | 42850 +++++++++++++++++
   lecture_stt/output/cli_experiments/setting_07/earnings21_4330115.srt              |  1407 +
   lecture_stt/output/cli_experiments/setting_07/earnings21_4330115.txt              |   703 +
   lecture_stt/output/cli_experiments/setting_08/earnings21_4330115.json             | 43340 +++++++++++++++++
   lecture_stt/output/cli_experiments/setting_08/earnings21_4330115.srt              |  1711 +
   lecture_stt/output/cli_experiments/setting_08/earnings21_4330115.txt              |   855 +
   lecture_stt/output/cli_experiments/setting_09/earnings21_4330115.json             |   174 +
   lecture_stt/output/cli_experiments/setting_09/earnings21_4330115.srt              |    11 +
   lecture_stt/output/cli_experiments/setting_09/earnings21_4330115.txt              |     5 +
   lecture_stt/output/cli_experiments/setting_10b/earnings21_4330115.json            | 43078 +++++++++++++++++
   lecture_stt/output/cli_experiments/setting_10b/earnings21_4330115.srt             |  1659 +
   lecture_stt/output/cli_experiments/setting_10b/earnings21_4330115.txt             |   829 +
   lecture_stt/output/gpu_test_out/test_voice.json                                   |    98 +
   lecture_stt/output/gpu_test_out/test_voice.srt                                    |     7 +
   lecture_stt/output/gpu_test_out/test_voice.txt                                    |     3 +
   lecture_stt/output/hf_benchmark/earnings21_4330115.mp3                             |   Bin 0 -> 9836786 bytes
   lecture_stt/output/hf_benchmark/earnings21_4330115_reference.nlp                  |  6603 +++
   lecture_stt/output/hf_benchmark/gpu_run_result/earnings21_4330115.json             | 43478 ++++++++++++++++++
   lecture_stt/output/hf_benchmark/gpu_run_result/earnings21_4330115.srt              |  1543 +
   lecture_stt/output/hf_benchmark/gpu_run_result/earnings21_4330115.txt              |   771 +
   lecture_stt/output/test_voice.wav                                                 |   Bin 0 -> 328072 bytes
   lecture_stt/output/test_voice_16k.wav                                             |   Bin 0 -> 238100 bytes
   lecture_stt/scripts/benchmark_modes.py                                            |   326 +
   lecture_stt/scripts/download_hf_benchmark.py                                      |    74 +
   lecture_stt/scripts/evaluate_accuracy.py                                          |   131 +
   lecture_stt/scripts/run_hf_benchmark_gpu.py                                       |    80 +
   lecture_stt/scripts/test_30min_run.py                                             |    80 +
   lecture_stt/src/lecture_stt/__init__.py                                           |    10 +
   lecture_stt/src/lecture_stt/cli.py                                                |    64 +
   lecture_stt/src/lecture_stt/config.py                                             |    57 +
   lecture_stt/src/lecture_stt/core/entities.py                                      |    68 +
   lecture_stt/src/lecture_stt/core/exceptions.py                                    |    24 +
   lecture_stt/src/lecture_stt/core/gpu.py                                           |   150 +
   lecture_stt/src/lecture_stt/core/interfaces.py                                    |    52 +
   lecture_stt/src/lecture_stt/engines/factory.py                                     |    38 +
   lecture_stt/src/lecture_stt/engines/faster_whisper.py                             |   216 +
   lecture_stt/src/lecture_stt/engines/mock_engine.py                                 |    84 +
   lecture_stt/src/lecture_stt/exporters/factory.py                                   |    54 +
   lecture_stt/src/lecture_stt/exporters/json_exporter.py                            |    65 +
   lecture_stt/src/lecture_stt/exporters/srt_exporter.py                             |    82 +
   lecture_stt/src/lecture_stt/exporters/txt_exporter.py                             |    59 +
   lecture_stt/src/lecture_stt/pipeline/audio_extractor.py                           |    86 +
   lecture_stt/src/lecture_stt/pipeline/orchestrator.py                              |    89 +
   lecture_stt/src/lecture_stt/pipeline/validator.py                                 |   128 +
   lecture_stt/tests/conftest.py                                                     |    31 +
   lecture_stt/tests/test_entities.py                                                |    49 +
   lecture_stt/tests/test_pipeline.py                                                |    74 +
   lecture_stt/tests/test_validator.py                                               |    51 +
   104 files changed, 399837 insertions(+), 21 deletions(-)
```

---

## 2. Active Engineering Updates (November 20, 2026)

The following core modules were developed, tested, and optimized for batch throughput and GPU memory capping:

* `src/lecture_stt/cli.py`: Added `--batch-size` (`-b`) and `--gpu-cap` arguments.
* `src/lecture_stt/config.py`: Integrated batch normalization, 128 batch ceiling validation, and `gpu_memory_cap` range verification $[0.10, 0.95]$.
* `src/lecture_stt/core/gpu.py`: Added `get_vram_info()` via `nvcuda.dll` and `resolve_optimal_batch_size()` targeting a 60% memory ceiling.
* `src/lecture_stt/engines/faster_whisper.py`: Integrated `faster_whisper.BatchedInferencePipeline` with dynamic batch allocation and OOM fallback.
* `scripts/benchmark_batch_scaling.py`: Automated batch scaling and VRAM cap verification harness.
* `scripts/evaluate_all_models.py`: Ground-truth Levenshtein alignment evaluating WER across 5 models.
* `tests/test_gpu_batching.py`: Unit tests validating config normalization, VRAM queries, and batch clamping.
