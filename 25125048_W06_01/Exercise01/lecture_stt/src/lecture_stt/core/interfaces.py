from abc import ABC, abstractmethod
from pathlib import Path
from typing import List

from lecture_stt.core.entities import AudioMetadata, SpeechSegment, ValidationReport


class IASREngine(ABC):
    """Abstract Strategy interface for speech recognition backends."""

    @abstractmethod
    def load(self) -> None:
        """Initialize and allocate acoustic model weights to memory/VRAM."""
        pass

    @abstractmethod
    def transcribe(self, audio_path: Path) -> List[SpeechSegment]:
        """
        Transcribe conditioned 16kHz mono audio into forward-compatible SpeechSegment objects.
        """
        pass

    @property
    @abstractmethod
    def is_loaded(self) -> bool:
        """Return True if model weights are active in memory."""
        pass


class IAudioExtractor(ABC):
    """Abstract interface for extracting and conditioning audio streams."""

    @abstractmethod
    def extract_to_pcm(self, input_path: Path, output_wav: Path) -> AudioMetadata:
        """
        Demux and resample input media to standardized 16kHz Mono 16-bit PCM WAV.
        """
        pass


class IMediaValidator(ABC):
    """Abstract interface for pre-inference media verification."""

    @abstractmethod
    def validate(self, file_path: Path) -> ValidationReport:
        """
        Validate input media file integrity and constraints.
        """
        pass


class IExporter(ABC):
    """Abstract interface for serializing transcription results."""

    @property
    @abstractmethod
    def format_extension(self) -> str:
        """Return the target file extension (e.g., 'json', 'srt', 'txt')."""
        pass

    @abstractmethod
    def export(self, segments: List[SpeechSegment], output_dir: Path, base_name: str) -> Path:
        """
        Serialize SpeechSegments to disk and return destination Path.
        """
        pass
