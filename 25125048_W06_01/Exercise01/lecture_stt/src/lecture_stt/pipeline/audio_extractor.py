import shutil
import subprocess
import wave
from pathlib import Path

from lecture_stt.core.entities import AudioMetadata
from lecture_stt.core.exceptions import AudioExtractionError
from lecture_stt.core.interfaces import IAudioExtractor


class FFmpegAudioExtractor(IAudioExtractor):
    """
    Decouples and conditions audio into standardized 16kHz mono 16-bit PCM WAV.
    Includes native passthrough fallback for pre-conditioned 16kHz WAV files.
    """

    def __init__(self, target_sample_rate: int = 16000, target_channels: int = 1):
        self.target_sample_rate = target_sample_rate
        self.target_channels = target_channels

    def extract_to_pcm(self, input_path: Path, output_wav: Path) -> AudioMetadata:
        output_wav.parent.mkdir(parents=True, exist_ok=True)

        # Optimization / Fallback: If input is already a 16kHz Mono 16-bit WAV, avoid spawning FFmpeg
        if input_path.suffix.lower() == ".wav" and input_path.exists():
            try:
                with wave.open(str(input_path), "rb") as wf:
                    ch = wf.getnchannels()
                    sr = wf.getframerate()
                    sw = wf.getsampwidth()
                    frames = wf.getnframes()
                    if ch == self.target_channels and sr == self.target_sample_rate and sw == 2:
                        # Already matches target PCM specifications
                        shutil.copyfile(input_path, output_wav)
                        file_size = output_wav.stat().st_size
                        duration = frames / float(sr) if sr > 0 else 0.0
                        return AudioMetadata(
                            duration=duration,
                            sample_rate=sr,
                            channels=ch,
                            codec="pcm_s16le",
                            file_size_bytes=file_size,
                        )
            except Exception:
                pass  # Fall through to FFmpeg if wave read fails

        # Standard path: Use FFmpeg
        if not shutil.which("ffmpeg"):
            raise AudioExtractionError(
                "ffmpeg executable not found in system PATH. Please ensure FFmpeg is installed "
                "(e.g., 'winget install Gyan.FFmpeg')."
            )

        cmd = [
            "ffmpeg",
            "-y",                      # Overwrite output
            "-loglevel", "error",      # Suppress verbose banners
            "-i", str(input_path),
            "-vn",                     # Discard video track
            "-acodec", "pcm_s16le",    # 16-bit linear PCM
            "-ar", str(self.target_sample_rate),
            "-ac", str(self.target_channels),
            str(output_wav),
        ]

        try:
            subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, check=True)
        except subprocess.CalledProcessError as e:
            raise AudioExtractionError(f"FFmpeg audio extraction failed: {e.stderr.strip()}")

        if not output_wav.exists() or output_wav.stat().st_size == 0:
            raise AudioExtractionError(f"Extracted audio file is missing or empty at {output_wav}")

        file_size = output_wav.stat().st_size
        estimated_duration = file_size / (self.target_sample_rate * 2 * self.target_channels)

        return AudioMetadata(
            duration=estimated_duration,
            sample_rate=self.target_sample_rate,
            channels=self.target_channels,
            codec="pcm_s16le",
            file_size_bytes=file_size,
        )
