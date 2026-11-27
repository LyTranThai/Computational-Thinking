"""
Benchmark Runner for 54.76-Minute Audio File (4320211.wav)
Executes CLI commands for both 'small' and 'large-v3-turbo' models
with --no-vad and 60% GPU Memory Cap Auto-Tuning.
"""

import datetime
import os
import subprocess
import sys
import time
from pathlib import Path

sys.stdout.reconfigure(line_buffering=True)

PROJECT_ROOT = Path(__file__).resolve().parent.parent
PYTHON_EXE = PROJECT_ROOT / ".venv" / "Scripts" / "python.exe"
AUDIO_FILE = Path(r"C:\Users\Admin\Downloads\4320211.wav")
OUT_BASE = PROJECT_ROOT / "output" / "eval_4320211"
OUT_BASE.mkdir(parents=True, exist_ok=True)

sys.path.insert(0, str(PROJECT_ROOT / "src"))
from lecture_stt.core.gpu import GPUManager


def get_vram_usage():
    info = GPUManager.get_vram_info()
    used = info["total_mb"] - info["free_mb"]
    pct = (used / info["total_mb"]) * 100
    return used, info["total_mb"], pct


def run_model(model_name: str):
    out_dir = OUT_BASE / model_name
    out_dir.mkdir(parents=True, exist_ok=True)

    cmd = [
        str(PYTHON_EXE),
        "-m", "lecture_stt.cli",
        "--file", str(AUDIO_FILE),
        "--output-dir", str(out_dir),
        "--model", model_name,
        "--device", "cuda",
        "--compute-type", "int8_float16",
        "--beam-size", "1",
        "--gpu-cap", "0.60",
        "--no-vad",
    ]

    print("=" * 90)
    print(f"STARTING CLI EXECUTION: Model '{model_name}' (Target 60% VRAM Cap, --no-vad)")
    print(f"Command: {' '.join(cmd)}")
    print("=" * 90, flush=True)

    t_start = time.perf_counter()
    vram_samples = []

    # Launch process
    proc = subprocess.Popen(
        cmd,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        bufsize=1,
    )

    # Stream output and monitor VRAM
    for line in proc.stdout:
        print(line, end="", flush=True)
        # Periodic VRAM sample
        try:
            used, total, pct = get_vram_usage()
            vram_samples.append((used, pct))
        except Exception:
            pass

    proc.wait()
    t_elapsed = time.perf_counter() - t_start

    if proc.returncode != 0:
        print(f"[!] Command failed with exit code {proc.returncode}", file=sys.stderr)
        return None

    max_vram_mb = max((s[0] for s in vram_samples), default=0.0)
    max_vram_pct = max((s[1] for s in vram_samples), default=0.0)

    # Check generated files
    json_file = out_dir / f"{AUDIO_FILE.stem}.json"
    srt_file = out_dir / f"{AUDIO_FILE.stem}.srt"
    txt_file = out_dir / f"{AUDIO_FILE.stem}.txt"

    segments_count = 0
    words_count = 0
    if json_file.exists():
        import json
        with open(json_file, "r", encoding="utf-8") as f:
            data = json.load(f)
            segments_count = data.get("total_segments", len(data.get("segments", [])))
            for s in data.get("segments", []):
                words_count += len(s.get("words", []))

    audio_dur = 3285.82  # 54.76 mins
    speed_factor = audio_dur / t_elapsed if t_elapsed > 0 else 0.0

    return {
        "model": model_name,
        "runtime_sec": round(t_elapsed, 2),
        "runtime_min": round(t_elapsed / 60, 2),
        "speed_factor": round(speed_factor, 1),
        "peak_vram_mb": round(max_vram_mb, 1),
        "peak_vram_pct": round(max_vram_pct, 1),
        "segments": segments_count,
        "words": words_count,
        "txt_path": str(txt_file),
    }


def main():
    print("#" * 90)
    print("55-MINUTE REAL AUDIO EVALUATION HARNESS: 4320211.wav")
    print("Testing Models: 'small' and 'large-v3-turbo' on NVIDIA GeForce RTX 2050")
    print("#" * 90 + "\n", flush=True)

    models = ["small", "large-v3-turbo"]
    results = []

    for m in models:
        res = run_model(m)
        if res:
            results.append(res)
        print("\n" + "-" * 90 + "\n", flush=True)

    print("=" * 90)
    print("FINAL 55-MINUTE AUDIO TRANSCRIPTION & RESOURCE SUMMARY")
    print("=" * 90)
    header = f"{'Model':<16} | {'Runtime (s)':<12} | {'Runtime (min)':<14} | {'Speedup':<10} | {'Peak VRAM':<14} | {'VRAM %':<10} | {'Words':<8}"
    print(header)
    print("-" * len(header))
    for r in results:
        vram_str = f"{r['peak_vram_mb']} MB"
        pct_str = f"{r['peak_vram_pct']}%"
        if r['peak_vram_pct'] <= 65:
            pct_str += " [PASS]"
        else:
            pct_str += " [FAIL]"
        print(f"{r['model']:<16} | {r['runtime_sec']:<12.2f} | {r['runtime_min']:<14.2f} | {r['speed_factor']:<9.1f}x | {vram_str:<14} | {pct_str:<10} | {r['words']:<8}")
    print("=" * 90 + "\n", flush=True)


if __name__ == "__main__":
    main()
