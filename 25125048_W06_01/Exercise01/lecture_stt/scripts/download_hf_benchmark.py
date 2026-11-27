"""
Downloader for Hugging Face ASR Longform Benchmark Dataset.
Downloads a curated longform benchmark audio (40.98 minutes, ~9.4 MB)
from the Earnings-21 benchmark track of 'hf-audio/asr-leaderboard-longform'.
"""

import datetime
import os
import sys
import time
import urllib.request
from pathlib import Path

# Force unbuffered streaming
sys.stdout.reconfigure(line_buffering=True)

PROJECT_ROOT = Path(__file__).resolve().parent.parent


def log_dl(msg: str) -> None:
    now = datetime.datetime.now().strftime("%H:%M:%S.%f")[:-3]
    print(f"[{now}] [HF-DOWNLOAD] {msg}", flush=True)


def download_earnings21_benchmark(file_id: str = "4330115") -> Path:
    """
    Downloads an exact 40.98-minute earnings call audio from the official Earnings-21
    corpus featured in https://huggingface.co/datasets/hf-audio/asr-leaderboard-longform.
    
    File 4330115:
      Company: Culp Inc
      Duration: 2,458.9 seconds (40.98 minutes)
      Size: ~9.38 MB (MP3)
    """
    dest_dir = PROJECT_ROOT / "output" / "hf_benchmark"
    dest_dir.mkdir(parents=True, exist_ok=True)
    out_file = dest_dir / f"earnings21_{file_id}.mp3"

    if out_file.exists() and out_file.stat().st_size > 9 * 1024 * 1024:
        log_dl(f"Benchmark file already downloaded: {out_file} ({out_file.stat().st_size / (1024*1024):.2f} MB)")
        return out_file

    url = f"https://raw.githubusercontent.com/revdotcom/speech-datasets/main/earnings21/media/{file_id}.mp3"
    log_dl(f"Initiating download from Hugging Face ASR Leaderboard corpus (Earnings-21):")
    log_dl(f"URL: {url}")
    log_dl(f"Target destination: {out_file}")

    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"})
    t_start = time.perf_counter()

    with urllib.request.urlopen(req, timeout=30) as resp:
        total_size = int(resp.headers.get("content-length", 0))
        downloaded = 0
        chunk_size = 64 * 1024  # 64 KB

        with open(out_file, "wb") as f:
            while True:
                chunk = resp.read(chunk_size)
                if not chunk:
                    break
                f.write(chunk)
                downloaded += len(chunk)
                if total_size > 0:
                    pct = (downloaded / total_size) * 100
                    if downloaded % (512 * 1024) < chunk_size:
                        log_dl(f"Progress: {pct:5.1f}% | Downloaded: {downloaded / (1024*1024):.2f} / {total_size / (1024*1024):.2f} MB")

    t_elapsed = time.perf_counter() - t_start
    log_dl(f"Download complete in {t_elapsed:.2f}s! File saved to: {out_file} ({out_file.stat().st_size / (1024*1024):.2f} MB)")
    return out_file


if __name__ == "__main__":
    download_earnings21_benchmark()
