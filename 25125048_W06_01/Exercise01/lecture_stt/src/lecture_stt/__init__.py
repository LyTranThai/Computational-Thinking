"""
Lecture STT - Standalone Speech-to-Text Pipeline
"""

import os
import shutil
from pathlib import Path

__version__ = "0.1.0"

# Automatically discover winget Gyan.FFmpeg if ffmpeg is not currently in system PATH
if not shutil.which("ffmpeg"):
    winget_ffmpeg = Path(r"C:\Users\Admin\AppData\Local\Microsoft\WinGet\Packages\Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe\ffmpeg-9.0.2-full_build\bin")
    if (winget_ffmpeg / "ffmpeg.exe").exists():
        os.environ["PATH"] = str(winget_ffmpeg) + os.pathsep + os.environ.get("PATH", "")
