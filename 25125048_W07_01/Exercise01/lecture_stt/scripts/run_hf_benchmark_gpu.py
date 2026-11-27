"""
Benchmark Execution of 41-Minute Real-World Hugging Face Earnings-21 Audio on NVIDIA GPU.
Target File: earnings21_4330115.mp3 (40.98 minutes, 2,458.90s)
"""

import sys
import time
import tracemalloc
from pathlib import Path

# Force unbuffered streaming
sys.stdout.reconfigure(line_buffering=True)

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT / "src"))

import lecture_stt
from lecture_stt.config import ComputePrecision, PipelineConfig, RunDevice
from lecture_stt.pipeline.orchestrator import STTPipeline


def main():
    test_audio = PROJECT_ROOT / "output" / "hf_benchmark" / "earnings21_4330115.mp3"
    out_dir = PROJECT_ROOT / "output" / "hf_benchmark" / "gpu_run_result"
    out_dir.mkdir(parents=True, exist_ok=True)

    print("=" * 90, flush=True)
    print("HUGGING FACE LONGFORM BENCHMARK (EARNINGS-21) - GPU ACCELERATED RUN", flush=True)
    print(f"File:     {test_audio.name}")
    print(f"Size:     {test_audio.stat().st_size / (1024*1024):.2f} MB")
    print(f"Hardware: NVIDIA GeForce RTX 2050 (CUDA int8_float16 Tensor Cores)")
    print("=" * 90, flush=True)

    config = PipelineConfig(
        file_path=test_audio,
        output_dir=out_dir,
        model_name="tiny",
        device=RunDevice.CUDA,
        compute_type=ComputePrecision.INT8_FLOAT16,
        beam_size=1,
        vad_filter=True,
        word_timestamps=True,
    )

    tracemalloc.start()
    t_start = time.perf_counter()

    pipeline = STTPipeline(config)
    result = pipeline.run()

    t_elapsed = time.perf_counter() - t_start
    current_mem, peak_mem = tracemalloc.get_traced_memory()
    tracemalloc.stop()

    peak_ram_mb = peak_mem / (1024 * 1024)
    speed_factor = result.audio_duration_seconds / t_elapsed if t_elapsed > 0 else 0.0

    print("\n" + "=" * 90, flush=True)
    print("41-MINUTE HUGGING FACE BENCHMARK COMPLETED ON GPU!", flush=True)
    print("=" * 90, flush=True)
    print(f"Audio Duration:     {result.audio_duration_seconds:.2f} s ({result.audio_duration_seconds/60:.2f} minutes)")
    print(f"Total Wall Runtime: {t_elapsed:.2f} s ({t_elapsed/60:.2f} minutes)")
    print(f"Speed Factor:       {speed_factor:.2f}x faster than real-time playback")
    print(f"Peak RAM:           {peak_ram_mb:.1f} MB")
    print(f"Total Segments:     {len(result.segments)}")
    total_words = sum(len(s.words) for s in result.segments)
    print(f"Total Words:        {total_words}")
    print("=" * 90, flush=True)

    if result.segments:
        print(f"First Segment: [{result.segments[0].start_time:.2f}s -> {result.segments[0].end_time:.2f}s]: \"{result.segments[0].text}\"")
        mid = result.segments[len(result.segments)//2]
        print(f"Mid Segment:   [{mid.start_time:.2f}s -> {mid.end_time:.2f}s]: \"{mid.text}\"")
        last = result.segments[-1]
        print(f"Last Segment:  [{last.start_time:.2f}s -> {last.end_time:.2f}s]: \"{last.text}\"")
    print("=" * 90 + "\n", flush=True)


if __name__ == "__main__":
    main()
