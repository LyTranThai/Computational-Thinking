"""
Standalone Benchmark & Validation Harness for lecture_stt CLI Parameter Modes.

Evaluates and compares:
1. Runtime (Latency & Real-Time Factor RTF)
2. Resource Consumption (Peak RAM & Device Target)
3. Output Metrics (Segment Count, Word Tokens, Mean Confidence)

Usage:
    # Run using the synthetic 15s local test audio (zero network download):
    python -u lecture_stt/scripts/benchmark_modes.py

    # Run on a real local lecture file:
    python -u lecture_stt/scripts/benchmark_modes.py -f path/to/lecture.mp4
"""

import argparse
import datetime
import math
import os
import struct
import sys
import time
import tracemalloc
import wave
from dataclasses import dataclass
from pathlib import Path
from typing import List

# Force unbuffered stdout so background logs stream immediately in real time
sys.stdout.reconfigure(line_buffering=True)

# Add src to path so this script can be executed standalone without re-installing
PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT / "src"))

from lecture_stt.config import ComputePrecision, PipelineConfig, RunDevice
from lecture_stt.pipeline.orchestrator import STTPipeline


def log_debug(message: str) -> None:
    now = datetime.datetime.now().strftime("%H:%M:%S.%f")[:-3]
    print(f"[{now}] [DEBUG] {message}", flush=True)


@dataclass
class BenchmarkResult:
    mode_name: str
    description: str
    elapsed_time: float
    audio_duration: float
    rtf: float
    peak_ram_mb: float
    device_used: str
    compute_type: str
    segments_count: int
    words_count: int
    avg_confidence: float


def generate_synthetic_lecture_audio(output_path: Path, duration_s: float = 15.0) -> Path:
    """
    Synthesize a 16kHz mono WAV file containing alternating speech-like harmonic bursts
    and distinct silent pauses (to clearly benchmark VAD silence trimming).
    100% OFFLINE, LOCAL GENERATION. ZERO NETWORK DOWNLOAD.
    """
    output_path.parent.mkdir(parents=True, exist_ok=True)
    sample_rate = 16000
    total_samples = int(sample_rate * duration_s)

    log_debug(f"Synthesizing {duration_s:.1f}s synthetic lecture audio locally at: {output_path.name}")
    with wave.open(str(output_path), "wb") as wf:
        wf.setnchannels(1)  # Mono
        wf.setsampwidth(2)  # 16-bit PCM
        wf.setframerate(sample_rate)

        samples = []
        for i in range(total_samples):
            t = i / sample_rate
            # 3.0s simulated speech formant burst, 2.0s silence pause
            is_speech_interval = (0.5 <= (t % 5.0) <= 3.5)
            if is_speech_interval:
                # Harmonic mixture of vocal formants
                val = (
                    0.5 * math.sin(2 * math.pi * 150 * t)
                    + 0.3 * math.sin(2 * math.pi * 300 * t)
                    + 0.2 * math.sin(2 * math.pi * 750 * t)
                )
                sample = int(val * 12000)
            else:
                sample = int((i % 7) - 3)
            samples.append(sample)

        raw_bytes = struct.pack(f"<{len(samples)}h", *samples)
        wf.writeframes(raw_bytes)

    log_debug(f"Local audio generation complete ({output_path.stat().st_size} bytes).")
    return output_path


def run_single_benchmark(
    name: str,
    description: str,
    config: PipelineConfig,
) -> BenchmarkResult:
    log_debug(f"--- STARTING BENCHMARK: [{name}] ---")
    log_debug(f"Parameters: device={config.device.value}, compute={config.compute_type.value}, "
              f"beam_size={config.beam_size}, vad={config.vad_filter}, words={config.word_timestamps}")

    tracemalloc.start()
    t_start = time.perf_counter()

    pipeline = STTPipeline(config)
    result = pipeline.run()

    t_elapsed = time.perf_counter() - t_start
    current_mem, peak_mem = tracemalloc.get_traced_memory()
    tracemalloc.stop()

    peak_ram_mb = peak_mem / (1024 * 1024)
    rtf = result.audio_duration_seconds / t_elapsed if t_elapsed > 0 else 0.0

    segments = result.segments
    total_segments = len(segments)
    total_words = sum(len(s.words) for s in segments)
    avg_conf = (
        sum(s.confidence for s in segments) / total_segments
        if total_segments > 0
        else 0.0
    )

    resolved_device = getattr(pipeline.engine, "_active_device", config.device.value)
    resolved_compute = getattr(pipeline.engine, "_active_compute_type", config.compute_type.value)

    log_debug(f"--- COMPLETED: [{name}] in {t_elapsed:.2f}s | RTF: {rtf:.2f}x | Peak RAM: {peak_ram_mb:.1f}MB ---")

    return BenchmarkResult(
        mode_name=name,
        description=description,
        elapsed_time=t_elapsed,
        audio_duration=result.audio_duration_seconds,
        rtf=rtf,
        peak_ram_mb=peak_ram_mb,
        device_used=resolved_device,
        compute_type=resolved_compute,
        segments_count=total_segments,
        words_count=total_words,
        avg_confidence=avg_conf,
    )


def print_markdown_report(results: List[BenchmarkResult], audio_duration: float):
    print("\n" + "=" * 96, flush=True)
    print("                     LECTURE_STT PARAMETER MODES BENCHMARK REPORT", flush=True)
    print("=" * 96, flush=True)
    print(f"Input Audio Duration: {audio_duration:.2f} seconds\n", flush=True)

    header = (
        f"| {'Mode / Configuration':<24} | {'Target':<10} | {'Compute':<12} | "
        f"{'Words':<5} | {'Latency':<8} | {'RTF (Speed)':<11} | {'Peak RAM':<9} |"
    )
    separator = (
        f"|:{'-'*24}-|-{'-'*10}:|-{'-'*12}:|-{'-'*5}:|-{'-'*8}:|-{'-'*11}:|-{'-'*9}:|"
    )
    print(header, flush=True)
    print(separator, flush=True)

    for r in results:
        target_str = f"{r.device_used}"
        compute_str = f"{r.compute_type}"
        row = (
            f"| {r.mode_name:<24} | {target_str:>10} | {compute_str:>12} | "
            f"{str(r.words_count):>5} | {r.elapsed_time:>6.2f}s | "
            f"{r.rtf:>9.2f}x | {r.peak_ram_mb:>7.1f}MB |"
        )
        print(row, flush=True)

    print("\n" + "=" * 96, flush=True)
    print("SUMMARY & ARCHITECTURAL INSIGHTS:", flush=True)
    print("=" * 96, flush=True)
    print("1. Beam Size Optimization:")
    print("   - Beam Size 1 (Greedy) avoids multi-path hypothesis expansion, reducing decoder latency.")
    print("   - Beam Size 5 is crucial for complex lecture terminology and difficult acoustic conditions.")
    print("\n2. Hardware & Precision Optimization:")
    print("   - INT8 Quantization slashes RAM footprint and optimizes vector math (AVX2/AVX-512 on CPU).")
    print("   - GPU int8_float16 gives maximum throughput when CUDA libraries are present.")
    print("\n3. Silence Filtering (Silero VAD):")
    print("   - Detects and trims lecturer pauses, blackboard writing periods, and room ambience.")
    print("   - Prevents Whisper decoder hallucination loops over silent intervals.")
    print("\n4. Word-Level Alignment:")
    print("   - Word timestamps provide millisecond-precision tokens needed for Phase 2/3 slide synchronization.")
    print("=" * 96 + "\n", flush=True)


def main():
    parser = argparse.ArgumentParser(description="Benchmark lecture_stt CLI parameter modes.")
    parser.add_argument(
        "-f", "--file",
        type=Path,
        default=None,
        help="Path to local lecture audio/video file. If omitted, local synthetic audio is generated.",
    )
    parser.add_argument(
        "--model",
        type=str,
        default="tiny",
        help="Model to use for benchmarking comparison (default: 'tiny' for fast execution).",
    )
    args = parser.parse_args()

    benchmark_dir = PROJECT_ROOT / "output" / "benchmark"
    benchmark_dir.mkdir(parents=True, exist_ok=True)

    log_debug("Stage 0: Checking environment and input media...")
    if args.file and args.file.exists():
        test_file = args.file
        log_debug(f"Using user-supplied local media file: {test_file}")
        audio_dur = 30.0
    else:
        test_file = benchmark_dir / "calibrated_synthetic_lecture.wav"
        audio_dur = 15.0
        log_debug(f"No external file provided. Generating local synthetic audio fixture: {test_file.name}")
        generate_synthetic_lecture_audio(test_file, duration_s=audio_dur)

    results: List[BenchmarkResult] = []

    # 1. Mode 1: CPU High-Accuracy (Beam 5, VAD ON, Words ON)
    cfg_accurate = PipelineConfig(
        file_path=test_file,
        output_dir=benchmark_dir / "mode_high_accuracy",
        model_name=args.model,
        device=RunDevice.CPU,
        compute_type=ComputePrecision.INT8,
        beam_size=5,
        vad_filter=True,
        word_timestamps=True,
    )
    results.append(
        run_single_benchmark(
            "1. High-Accuracy (CPU)",
            "Beam=5, VAD=On, WordTimestamps=On",
            cfg_accurate,
        )
    )

    # 2. Mode 2: CPU Fast Greedy (Beam 1, VAD ON, Words ON)
    cfg_greedy = PipelineConfig(
        file_path=test_file,
        output_dir=benchmark_dir / "mode_greedy",
        model_name=args.model,
        device=RunDevice.CPU,
        compute_type=ComputePrecision.INT8,
        beam_size=1,
        vad_filter=True,
        word_timestamps=True,
    )
    results.append(
        run_single_benchmark(
            "2. Fast Greedy (CPU)",
            "Beam=1 (Greedy), VAD=On, WordTimestamps=On",
            cfg_greedy,
        )
    )

    # 3. Mode 3: Coarse Segment Mode (Words OFF)
    cfg_no_words = PipelineConfig(
        file_path=test_file,
        output_dir=benchmark_dir / "mode_no_words",
        model_name=args.model,
        device=RunDevice.CPU,
        compute_type=ComputePrecision.INT8,
        beam_size=1,
        vad_filter=True,
        word_timestamps=False,
    )
    results.append(
        run_single_benchmark(
            "3. Coarse Subtitle Mode",
            "Beam=1, VAD=On, WordTimestamps=OFF",
            cfg_no_words,
        )
    )

    # 4. Mode 4: Raw Audio without VAD
    cfg_no_vad = PipelineConfig(
        file_path=test_file,
        output_dir=benchmark_dir / "mode_no_vad",
        model_name=args.model,
        device=RunDevice.CPU,
        compute_type=ComputePrecision.INT8,
        beam_size=1,
        vad_filter=False,
        word_timestamps=True,
    )
    results.append(
        run_single_benchmark(
            "4. Unfiltered Raw Audio",
            "Beam=1, VAD=OFF (Processes Silence)",
            cfg_no_vad,
        )
    )

    # 5. Mode 5: Mock Mode (Zero-GPU CI Baseline)
    cfg_mock = PipelineConfig(
        file_path=test_file,
        output_dir=benchmark_dir / "mode_mock",
        model_name="mock",
        device=RunDevice.CPU,
        compute_type=ComputePrecision.DEFAULT,
        beam_size=1,
        vad_filter=False,
        word_timestamps=True,
    )
    results.append(
        run_single_benchmark(
            "5. Instant CI / Mock",
            "Zero GPU weights, instant mock inference",
            cfg_mock,
        )
    )

    print_markdown_report(results, audio_dur)


if __name__ == "__main__":
    main()
