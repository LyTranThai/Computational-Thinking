"""
30-Minute Audio Benchmark Execution Script.
Transcribes an exact 30.0-minute (1800.0-second) WAV file and reports the exact runtime and metrics.
"""

import datetime
import os
import sys
import time
import tracemalloc
from pathlib import Path

# Unbuffered output
sys.stdout.reconfigure(line_buffering=True)

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT / "src"))

import lecture_stt  # Auto-discovers FFmpeg
from lecture_stt.config import ComputePrecision, PipelineConfig, RunDevice
from lecture_stt.pipeline.orchestrator import STTPipeline


def main():
    test_wav = PROJECT_ROOT / "output" / "benchmark" / "lecture_30min.wav"
    out_dir = PROJECT_ROOT / "output" / "benchmark" / "run_30min_result"
    out_dir.mkdir(parents=True, exist_ok=True)

    print("=" * 80, flush=True)
    print("STARTING 30-MINUTE AUDIO BENCHMARK EXECUTION", flush=True)
    print(f"Target File: {test_wav}")
    print(f"File Size:   {test_wav.stat().st_size / (1024*1024):.1f} MB", flush=True)
    print("=" * 80, flush=True)

    config = PipelineConfig(
        file_path=test_wav,
        output_dir=out_dir,
        model_name="tiny",
        device=RunDevice.CPU,
        compute_type=ComputePrecision.INT8,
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
    rtf = result.audio_duration_seconds / t_elapsed if t_elapsed > 0 else 0.0

    print("\n" + "=" * 80, flush=True)
    print("30-MINUTE TEST COMPLETED SUCCESSFULLY!", flush=True)
    print("=" * 80, flush=True)
    print(f"Audio Duration:     {result.audio_duration_seconds:.2f} s ({result.audio_duration_seconds/60:.1f} minutes)")
    print(f"Total Wall Runtime: {t_elapsed:.2f} s ({t_elapsed/60:.2f} minutes)")
    print(f"Real-Time Speed:    {rtf:.2f}x (processing is {rtf:.1f}x faster than real-time playback)")
    print(f"Peak RAM Allocated: {peak_ram_mb:.1f} MB")
    print(f"Segments Extracted: {len(result.segments)}")
    total_words = sum(len(s.words) for s in result.segments)
    print(f"Total Words:        {total_words}")
    print("=" * 80, flush=True)

    if result.segments:
        first = result.segments[0]
        last = result.segments[-1]
        print(f"First Segment: [{first.start_time:.2f}s -> {first.end_time:.2f}s]: {first.text}")
        print(f"Last Segment:  [{last.start_time:.2f}s -> {last.end_time:.2f}s]: {last.text}")
    print("=" * 80 + "\n", flush=True)


if __name__ == "__main__":
    main()
