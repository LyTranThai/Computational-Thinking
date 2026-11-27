import struct
import wave
from pathlib import Path
import pytest


@pytest.fixture
def sample_wav_file(tmp_path: Path) -> Path:
    """Generate a valid 1.0-second 16kHz Mono 16-bit PCM WAV file."""
    wav_path = tmp_path / "test_audio.wav"
    sample_rate = 16000
    duration_s = 1.0
    num_samples = int(sample_rate * duration_s)

    with wave.open(str(wav_path), "wb") as wf:
        wf.setnchannels(1)        # Mono
        wf.setsampwidth(2)        # 16-bit
        wf.setframerate(sample_rate)
        # Generate low-amplitude 440Hz sine wave tone
        samples = [int(1000 * (i % 36) / 36) for i in range(num_samples)]
        raw_bytes = struct.pack(f"<{len(samples)}h", *samples)
        wf.writeframes(raw_bytes)

    return wav_path


@pytest.fixture
def empty_file(tmp_path: Path) -> Path:
    """Create a 0-byte corrupted test file."""
    bad_path = tmp_path / "empty.mp4"
    bad_path.touch()
    return bad_path
