"""
Official ASR Accuracy & Word Error Rate (WER) Evaluation Script.
Computes ground truth Levenshtein alignment between the official
Earnings-21 human transcript and all 10 CLI experimental settings.
"""

import re
import sys
import urllib.request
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


def fast_wer(ref: List[str], hyp: List[str]) -> Tuple[float, int, int, int]:
    """
    Computes Levenshtein distance between two word sequences using dynamic programming.
    Returns: (wer, substitutions, deletions, insertions)
    """
    n = len(ref)
    m = len(hyp)
    if n == 0:
        return (0.0 if m == 0 else 1.0, 0, 0, m)

    # Use two rows for memory efficiency: d[j] is distance to hyp[:j]
    # To track S, D, I, we can maintain the DP matrix
    # Since n, m ~ 6600, allocate flat 1D buffer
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
                prev + cost       # Match or Substitution
            )
            prev = temp

    total_edits = dp[m]
    wer = total_edits / float(n)
    return wer, total_edits


def load_reference() -> List[str]:
    ref_path = PROJECT_ROOT / "output" / "hf_benchmark" / "earnings21_4330115_reference.nlp"
    if not ref_path.exists():
        url = "https://raw.githubusercontent.com/revdotcom/speech-datasets/main/earnings21/transcripts/nlp_references/4330115.nlp"
        with urllib.request.urlopen(url) as resp:
            ref_path.write_bytes(resp.read())

    ref_words = []
    with open(ref_path, "r", encoding="utf-8") as f:
        lines = f.read().splitlines()
        for line in lines[1:]:
            parts = line.split("|")
            if parts and parts[0].strip():
                ref_words.append(parts[0].strip())
    return normalize_text(" ".join(ref_words))


def evaluate_all():
    ref_tokens = load_reference()
    print(f"Loaded ground-truth reference: {len(ref_tokens)} normalized words\n")

    settings = [
        ("01. Baseline Production (tiny)", PROJECT_ROOT / "output" / "hf_benchmark" / "gpu_run_result" / "earnings21_4330115.txt", "CUDA int8_float16, beam=1, vad=True"),
        ("02. Raw Stream (--no-vad)", PROJECT_ROOT / "output" / "cli_experiments" / "setting_02" / "earnings21_4330115.txt", "no-vad, continuous audio"),
        ("03. Coarse Subtitles", PROJECT_ROOT / "output" / "cli_experiments" / "setting_03" / "earnings21_4330115.txt", "no-word-timestamps"),
        ("04. Full FP16 Precision", PROJECT_ROOT / "output" / "cli_experiments" / "setting_04" / "earnings21_4330115.txt", "float16 unquantized"),
        ("05. Strict VAD (0.7)", PROJECT_ROOT / "output" / "cli_experiments" / "setting_05" / "earnings21_4330115.txt", "vad-threshold 0.7"),
        ("06. Permissive VAD (0.3)", PROJECT_ROOT / "output" / "cli_experiments" / "setting_06" / "earnings21_4330115.txt", "vad-threshold 0.3"),
        ("07. Forced English (-l en)", PROJECT_ROOT / "output" / "cli_experiments" / "setting_07" / "earnings21_4330115.txt", "-l en, language fixed"),
        ("08. Beam Search (beam=2)", PROJECT_ROOT / "output" / "cli_experiments" / "setting_08" / "earnings21_4330115.txt", "beam-size 2 dual-path"),
        ("09. Synthetic Engine (mock)", PROJECT_ROOT / "output" / "cli_experiments" / "setting_09" / "earnings21_4330115.txt", "mock synthetic transcript"),
        ("10b. Model Scaleup (base)", PROJECT_ROOT / "output" / "cli_experiments" / "setting_10b" / "earnings21_4330115.txt", "Whisper base model (74M)"),
    ]

    results = []
    for name, txt_path, desc in settings:
        if not txt_path.exists():
            continue
        hyp_text = txt_path.read_text(encoding="utf-8")
        hyp_tokens = normalize_text(hyp_text)
        wer, total_edits = fast_wer(ref_tokens, hyp_tokens)
        acc_pct = max(0.0, (1.0 - wer) * 100)
        results.append({
            "name": name,
            "desc": desc,
            "hyp_words": len(hyp_tokens),
            "edits": total_edits,
            "wer": wer,
            "accuracy": acc_pct,
        })

    print("=" * 96)
    print("         OFFICIAL GROUND-TRUTH ACCURACY & WORD ERROR RATE (WER) EVALUATION")
    print(f"         Dataset: Hugging Face Longform Benchmark (Earnings-21: 4330115, {len(ref_tokens)} Words)")
    print("=" * 96)
    header = f"| {'Setting / Configuration':<28} | {'Hyp Words':<10} | {'Total Edits':<11} | {'WER (%)':<10} | {'Accuracy (%)':<12} |"
    sep = f"|:{'-'*28}-|-{'-'*10}:|-{'-'*11}:|-{'-'*10}:|-{'-'*12}:|"
    print(header)
    print(sep)
    for r in results:
        row = f"| {r['name']:<28} | {r['hyp_words']:>10} | {r['edits']:>11} | {r['wer']*100:>9.2f}% | {r['accuracy']:>11.2f}% |"
        print(row)
    print("=" * 96)


if __name__ == "__main__":
    evaluate_all()
