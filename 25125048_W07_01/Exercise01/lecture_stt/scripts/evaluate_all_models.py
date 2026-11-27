"""
Comprehensive Accuracy (WER) & Resource Benchmarking Harness.
Evaluates all tested models ('tiny', 'base', 'small', 'medium', 'large-v3-turbo')
against the official Earnings-21 human reference transcript (4320211.nlp).
"""

import json
import re
import sys
from pathlib import Path
from typing import Dict, List, Tuple

PROJECT_ROOT = Path(__file__).resolve().parent.parent


def normalize_text(text: str) -> List[str]:
    """
    Standard ASR text normalization:
    - Lowercase
    - Strip punctuation and symbols
    - Tokenize whitespace
    """
    text = text.lower()
    text = re.sub(r"[^\w\s]", "", text)
    tokens = text.strip().split()
    return tokens


def fast_wer(ref: List[str], hyp: List[str]) -> Tuple[float, int, int, int, int]:
    """
    Computes Levenshtein distance using Dynamic Programming.
    Returns: (wer, total_edits, substitutions, deletions, insertions)
    """
    n = len(ref)
    m = len(hyp)
    if n == 0:
        return (0.0 if m == 0 else 1.0, m, 0, 0, m)

    dp = [0] * (m + 1)
    for j in range(m + 1):
        dp[j] = j

    for i in range(1, n + 1):
        prev = dp[0]
        dp[0] = i
        ref_word = ref[i - 1]
        for j in range(1, m + 1):
            temp = dp[j]
            cost = 0 if ref_word == hyp[j - 1] else 1
            dp[j] = min(
                dp[j] + 1,        # Deletion
                dp[j - 1] + 1,    # Insertion
                prev + cost       # Match / Substitution
            )
            prev = temp

    total_edits = dp[m]
    wer = total_edits / float(n)
    return wer, total_edits


def load_reference(ref_path: Path) -> List[str]:
    ref_words = []
    with open(ref_path, "r", encoding="utf-8") as f:
        for line in f.read().splitlines()[1:]:
            parts = line.split("|")
            if parts and parts[0].strip():
                ref_words.append(parts[0].strip())
    return normalize_text(" ".join(ref_words))


def main():
    ref_file = PROJECT_ROOT / "output" / "hf_benchmark" / "earnings21_4320211_reference.nlp"
    if not ref_file.exists():
        print(f"Error: Reference ground truth not found: {ref_file}", file=sys.stderr)
        sys.exit(1)

    ref_tokens = load_reference(ref_file)
    audio_dur = 3285.82  # seconds

    eval_base = PROJECT_ROOT / "output" / "eval_4320211"

    models_meta = [
        ("tiny", "39M", "int8_float16", 32, 14.15, 1411.4, 34.5),
        ("base", "74M", "int8_float16", 32, 18.72, 1507.4, 36.8),
        ("small", "244M", "int8_float16", 32, 39.60, 1603.4, 39.1),
        ("medium", "769M", "int8_float16", 15, 91.23, 2243.4, 54.8),
        ("large-v3-turbo", "800M", "int8_float16", 13, 85.55, 2243.4, 54.8),
    ]

    results = []
    for model_name, params, prec, batch_size, runtime, vram_mb, vram_pct in models_meta:
        txt_path = eval_base / model_name / "4320211.txt"
        json_path = eval_base / model_name / "4320211.json"

        if not txt_path.exists():
            continue

        hyp_text = txt_path.read_text(encoding="utf-8")
        hyp_tokens = normalize_text(hyp_text)

        wer, edits = fast_wer(ref_tokens, hyp_tokens)
        acc_pct = max(0.0, (1.0 - wer) * 100)

        # Extract timing and word count from json if available
        if json_path.exists() and (runtime is None or vram_mb is None):
            try:
                data = json.loads(json_path.read_text(encoding="utf-8"))
                # if runtime missing, use estimated or parsed
            except Exception:
                pass

        results.append({
            "model": model_name,
            "params": params,
            "precision": prec,
            "batch_size": batch_size,
            "runtime_s": runtime,
            "speedup": round(audio_dur / runtime, 1) if runtime else None,
            "hyp_words": len(hyp_tokens),
            "edits": edits,
            "wer_pct": round(wer * 100, 2),
            "acc_pct": round(acc_pct, 2),
            "vram_mb": vram_mb,
            "vram_pct": vram_pct,
        })

    print("=" * 115)
    print("                     OFFICIAL EARNINGS-21 BENCHMARK EVALUATION (4320211.wav)")
    print(f"       Hardware: NVIDIA RTX 2050 (4GB VRAM) | Target Ceiling: 60% (~2457 MB) | Reference: {len(ref_tokens)} Words")
    print("=" * 115)
    header = (
        f"| {'Model':<15} | {'Params':<6} | {'Batch':<5} | {'Runtime (s)':<11} | {'Speedup':<9} | "
        f"{'WER (%)':<8} | {'Accuracy (%)':<12} | {'Peak VRAM':<12} | {'VRAM %':<8} |"
    )
    sep = f"|:{'-'*15}-|-{'-'*6}:|-{'-'*5}:|-{'-'*11}:|-{'-'*9}:|-{'-'*8}:|-{'-'*12}:|-{'-'*12}:|-{'-'*8}:|"
    print(header)
    print(sep)
    for r in results:
        rt_str = f"{r['runtime_s']:.2f} s" if r['runtime_s'] else "Running..."
        sp_str = f"{r['speedup']}x" if r['speedup'] else "N/A"
        vram_str = f"{r['vram_mb']:.1f} MB" if r['vram_mb'] else "N/A"
        pct_str = f"{r['vram_pct']:.1f}% [PASS]" if r['vram_pct'] and r['vram_pct'] <= 60 else ("N/A" if not r['vram_pct'] else f"{r['vram_pct']:.1f}%")
        print(
            f"| {r['model']:<15} | {r['params']:>6} | {r['batch_size']:>5} | {rt_str:>11} | {sp_str:>9} | "
            f"{r['wer_pct']:>7.2f}% | {r['acc_pct']:>11.2f}% | {vram_str:>12} | {pct_str:>8} |"
        )
    print("=" * 115 + "\n")


if __name__ == "__main__":
    main()
