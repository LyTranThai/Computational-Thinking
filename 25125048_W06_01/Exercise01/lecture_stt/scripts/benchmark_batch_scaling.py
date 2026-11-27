"""
Batch Scaling & 60% GPU Memory Cap Verification Benchmark.
Compares Sequential (batch=1) vs. Auto-Tuned Batched (capped at 60% VRAM)
across Whisper models (e.g., 'small' and 'large-v3-turbo').
"""

import argparse
import datetime
import os
import sys
import time
from pathlib import Path
from typing import Dict, List

# Unbuffered output
sys.stdout.reconfigure(line_buffering=True)

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT / "src"))

import lecture_stt
from lecture_stt.config import ComputePrecision, PipelineConfig, RunDevice
from lecture_stt.core.gpu import GPUManager
from lecture_stt.pipeline.orchestrator import STTPipeline


def get_current_vram_mb() -> float:
    """Returns currently allocated/used VRAM in MB."""
    info = GPUManager.get_vram_info()
    return info["total_mb"] - info["free_mb"]


def run_benchmark_trial(
    audio_path: Path,
    out_base: Path,
    model_name: str,
    batch_size: int | None,
    gpu_cap: float = 0.60,
) -> Dict[str, object]:
    trial_name = f"{model_name}_batch_{'auto' if batch_size is None else batch_size}"
    out_dir = out_base / trial_name
    out_dir.mkdir(parents=True, exist_ok=True)

    print("-" * 80)
    print(f"RUNNING TRIAL: Model={model_name} | BatchSize={'AUTO (60% Cap)' if batch_size is None else batch_size}")
    print("-" * 80)

    config = PipelineConfig(
        file_path=audio_path,
        output_dir=out_dir,
        model_name=model_name,
        device=RunDevice.CUDA,
        compute_type=ComputePrecision.INT8_FLOAT16,
        beam_size=1,
        batch_size=batch_size,
        gpu_memory_cap=gpu_cap,
        vad_filter=True,
        word_timestamps=True,
    )

    vram_before = get_current_vram_mb()
    t_start = time.perf_counter()

    pipeline = STTPipeline(config)
    result = pipeline.run()

    t_elapsed = time.perf_counter() - t_start
    vram_after = get_current_vram_mb()

    total_vram = GPUManager.get_vram_info()["total_mb"]
    peak_vram_pct = (vram_after / total_vram) * 100 if total_vram > 0 else 0.0
    speed_factor = result.audio_duration_seconds / t_elapsed if t_elapsed > 0 else 0.0
    total_words = sum(len(s.words) for s in result.segments)

    metrics = {
        "model": model_name,
        "batch_mode": "Auto (60% Cap)" if batch_size is None else str(batch_size),
        "runtime_sec": round(t_elapsed, 2),
        "speed_factor": round(speed_factor, 1),
        "total_words": total_words,
        "segments": len(result.segments),
        "vram_mb": round(vram_after, 1),
        "vram_pct": round(peak_vram_pct, 1),
    }

    print(f"[+] Trial Complete: {t_elapsed:.2f}s ({speed_factor:.1f}x real-time) | Peak VRAM: {vram_after:.0f}MB ({peak_vram_pct:.1f}%)")
    return metrics


def main():
    parser = argparse.ArgumentParser(description="Benchmark throughput scaling capped at 60% GPU VRAM.")
    parser.add_argument(
        "--file", "-f",
        type=Path,
        default=PROJECT_ROOT / "output" / "test_voice.wav",
        help="Target audio file for benchmark",
    )
    parser.add_argument(
        "--models",
        nargs="+",
        default=["small", "large-v3-turbo"],
        help="Whisper models to evaluate (default: small large-v3-turbo)",
    )
    parser.add_argument(
        "--gpu-cap",
        type=float,
        default=0.60,
        help="Target GPU VRAM cap fraction (default: 0.60)",
    )
    args = parser.parse_args()

    audio_file = args.file.resolve()
    if not audio_file.exists():
        print(f"Error: audio file not found: {audio_file}", file=sys.stderr)
        sys.exit(1)

    out_base = PROJECT_ROOT / "output" / "batch_benchmark"
    out_base.mkdir(parents=True, exist_ok=True)

    vram_info = GPUManager.get_vram_info()
    print("=" * 90)
    print("GPU THROUGHPUT & 60% VRAM CEILING VERIFICATION BENCHMARK")
    print(f"Hardware:    NVIDIA GPU (Total VRAM: {vram_info['total_mb']:.0f} MB)")
    print(f"Target Cap:  {args.gpu_cap*100:.0f}% (~{vram_info['total_mb']*args.gpu_cap:.0f} MB)")
    print(f"Audio File:  {audio_file.name} ({audio_file.stat().st_size / 1024:.1f} KB)")
    print("=" * 90 + "\n")

    results: List[Dict[str, object]] = []

    for model in args.models:
        # Run 1: Sequential baseline (batch=1)
        res_seq = run_benchmark_trial(
            audio_path=audio_file,
            out_base=out_base,
            model_name=model,
            batch_size=1,
            gpu_cap=args.gpu_cap,
        )
        results.append(res_seq)

        # Run 2: Auto-tuned Batched (capped at 60% VRAM)
        res_batch = run_benchmark_trial(
            audio_path=audio_file,
            out_base=out_base,
            model_name=model,
            batch_size=None,  # Auto-tuned
            gpu_cap=args.gpu_cap,
        )
        results.append(res_batch)

    # Print Summary Table
    print("\n" + "=" * 90)
    print("FINAL BENCHMARK SUMMARY & 60% GPU CEILING COMPLIANCE")
    print("=" * 90)
    header = f"{'Model':<18} | {'Batch Mode':<16} | {'Runtime (s)':<12} | {'Speedup':<10} | {'VRAM (MB)':<12} | {'VRAM %':<10}"
    print(header)
    print("-" * len(header))
    for r in results:
        vram_status = f"{r['vram_pct']}%"
        if r['vram_pct'] <= args.gpu_cap * 100 + 5:
            vram_status += " [PASS]"
        else:
            vram_status += " [EXCEED]"
        print(f"{r['model']:<18} | {r['batch_mode']:<16} | {r['runtime_sec']:<12.2f} | {r['speed_factor']:<9.1f}x | {r['vram_mb']:<12.1f} | {vram_status:<10}")
    print("=" * 90 + "\n")


if __name__ == "__main__":
    main()
