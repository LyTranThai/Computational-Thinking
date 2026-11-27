from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, List, Optional


@dataclass(frozen=True)
class WordToken:
    """Fine-grained word token with millisecond temporal grounding."""
    word: str
    start: float
    end: float
    probability: float

    def __post_init__(self):
        if self.start > self.end:
            raise ValueError(f"Invalid timestamp interval: start ({self.start}) > end ({self.end})")
        if not (0.0 <= self.probability <= 1.0):
            raise ValueError(f"Probability must be within [0.0, 1.0], got {self.probability}")

    def to_dict(self) -> dict:
        return {
            "word": self.word,
            "start": round(self.start, 3),
            "end": round(self.end, 3),
            "probability": round(self.probability, 3),
        }


@dataclass(frozen=True)
class SpeechSegment:
    """
    Standardized, immutable speech chunk contract.
    Guaranteed forward-compatible with downstream slide alignment and indexing phases.
    """
    id: int
    start_time: float
    end_time: float
    text: str
    words: List[WordToken] = field(default_factory=list)
    confidence: float = 0.0

    def __post_init__(self):
        if self.start_time > self.end_time:
            raise ValueError(f"Segment start_time ({self.start_time}) cannot exceed end_time ({self.end_time})")

    @property
    def duration(self) -> float:
        return self.end_time - self.start_time

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "start_time": round(self.start_time, 3),
            "end_time": round(self.end_time, 3),
            "duration": round(self.duration, 3),
            "text": self.text,
            "confidence": round(self.confidence, 3),
            "words": [w.to_dict() for w in self.words],
        }


@dataclass(frozen=True)
class AudioMetadata:
    """Audio stream characteristics extracted during container probing."""
    duration: float
    sample_rate: int
    channels: int
    codec: str
    file_size_bytes: int


@dataclass(frozen=True)
class ValidationReport:
    """Result of pre-inference media container and safety inspection."""
    is_valid: bool
    duration: float
    sample_rate: int = 16000
    channels: int = 1
    file_format: str = "unknown"
    error_message: str = ""


@dataclass
class PipelineResult:
    """Summary of complete STT pipeline execution."""
    segments: List[SpeechSegment]
    processing_time_seconds: float
    audio_duration_seconds: float
    real_time_factor: float
    exported_files: Dict[str, Path] = field(default_factory=dict)
