import json
import shutil
import subprocess
import wave
from pathlib import Path

from lecture_stt.core.entities import ValidationReport
from lecture_stt.core.exceptions import MediaValidationError
from lecture_stt.core.interfaces import IMediaValidator


class MediaValidator(IMediaValidator):
    """
    Validates media container integrity, presence of audio, and duration bounds.
    Supports both relaxed mode (for rapid local testing) and strict mode (for production abuse prevention).
    Includes native Python wave fallback for .wav files when ffprobe is not installed.
    """

    def __init__(
        self,
        max_size_bytes: int = 2 * 1024**3,  # 2 GB
        min_duration: float = 600.0,         # 10 minutes
        max_duration: float = 10800.0,       # 3 hours
        strict: bool = False,
    ):
        self.max_size_bytes = max_size_bytes
        self.min_duration = min_duration
        self.max_duration = max_duration
        self.strict = strict

    def _validate_via_wave_fallback(self, file_path: Path) -> ValidationReport:
        try:
            with wave.open(str(file_path), "rb") as wf:
                channels = wf.getnchannels()
                sample_rate = wf.getframerate()
                frames = wf.getnframes()
                duration = frames / float(sample_rate) if sample_rate > 0 else 0.0

            if self.strict:
                raise MediaValidationError(
                    "Strict production validation requires ffprobe to verify video stream presence."
                )

            return ValidationReport(
                is_valid=True,
                duration=duration,
                sample_rate=sample_rate,
                channels=channels,
                file_format="wav",
            )
        except Exception as e:
            raise MediaValidationError(f"Failed to read WAV header: {e}") from e

    def validate(self, file_path: Path) -> ValidationReport:
        if not file_path.exists():
            raise MediaValidationError(f"File does not exist: {file_path}")

        if not file_path.is_file():
            raise MediaValidationError(f"Path is not a regular file: {file_path}")

        file_size = file_path.stat().st_size
        if file_size == 0:
            raise MediaValidationError(f"File is empty (0 bytes): {file_path}")

        if self.strict and file_size > self.max_size_bytes:
            raise MediaValidationError(
                f"File size ({file_size / (1024**2):.1f} MB) exceeds maximum allowed limit of "
                f"{self.max_size_bytes / (1024**2):.1f} MB."
            )

        # Fallback for .wav files when ffprobe is not in PATH
        if not shutil.which("ffprobe"):
            if file_path.suffix.lower() == ".wav":
                return self._validate_via_wave_fallback(file_path)
            raise MediaValidationError(
                "ffprobe executable not found in system PATH. Please ensure FFmpeg is installed "
                "(e.g., 'winget install Gyan.FFmpeg')."
            )

        cmd = [
            "ffprobe",
            "-v", "error",
            "-show_streams",
            "-show_format",
            "-of", "json",
            str(file_path),
        ]

        try:
            res = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, check=True)
            probe = json.loads(res.stdout)
        except subprocess.CalledProcessError as e:
            raise MediaValidationError(f"FFprobe failed to parse media container: {e.stderr.strip()}")
        except json.JSONDecodeError:
            raise MediaValidationError("Failed to decode metadata from FFprobe output.")

        streams = probe.get("streams", [])
        audio_stream = next((s for s in streams if s.get("codec_type") == "audio"), None)
        video_stream = next((s for s in streams if s.get("codec_type") == "video"), None)

        if not audio_stream:
            raise MediaValidationError(f"No audio stream found in '{file_path.name}'. ASR requires an audio track.")

        if self.strict and not video_stream:
            raise MediaValidationError(
                f"Lecture indexing requires both video and audio streams. No video stream found in '{file_path.name}'."
            )

        # Extract duration
        duration_str = probe.get("format", {}).get("duration")
        if duration_str is None:
            duration_str = audio_stream.get("duration", "0.0")

        try:
            duration = float(duration_str)
        except ValueError:
            duration = 0.0

        if self.strict:
            if duration < self.min_duration or duration > self.max_duration:
                raise MediaValidationError(
                    f"Video duration ({duration:.1f}s) is outside educational bounds "
                    f"[{self.min_duration:.1f}s, {self.max_duration:.1f}s]."
                )

        sample_rate = int(audio_stream.get("sample_rate", 16000))
        channels = int(audio_stream.get("channels", 1))
        file_format = probe.get("format", {}).get("format_name", "unknown")

        return ValidationReport(
            is_valid=True,
            duration=duration,
            sample_rate=sample_rate,
            channels=channels,
            file_format=file_format,
        )
