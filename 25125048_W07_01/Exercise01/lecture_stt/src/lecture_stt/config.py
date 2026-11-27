from dataclasses import dataclass, field
from enum import Enum
from pathlib import Path
from typing import List, Optional


class RunDevice(str, Enum):
    AUTO = "auto"
    CUDA = "cuda"
    CPU = "cpu"


class ComputePrecision(str, Enum):
    DEFAULT = "default"
    INT8 = "int8"
    INT8_FLOAT16 = "int8_float16"
    FLOAT16 = "float16"
    FLOAT32 = "float32"


@dataclass
class PipelineConfig:
    """Strongly-typed configuration for the STT pipeline."""
    file_path: Path
    output_dir: Path = field(default_factory=lambda: Path("./output"))
    model_name: str = "large-v3-turbo"
    language: Optional[str] = None
    device: RunDevice = RunDevice.AUTO
    compute_type: ComputePrecision = ComputePrecision.DEFAULT
    beam_size: int = 5
    batch_size: Optional[int] = None
    gpu_memory_cap: float = 0.60
    vad_filter: bool = True
    vad_threshold: float = 0.5
    word_timestamps: bool = True
    strict_validation: bool = False
    min_duration: float = 600.0
    max_duration: float = 10800.0
    export_formats: List[str] = field(default_factory=lambda: ["json", "srt", "txt"])

    def __post_init__(self):
        # Path normalization
        if isinstance(self.file_path, str):
            self.file_path = Path(self.file_path)
        self.file_path = self.file_path.expanduser().resolve()

        if isinstance(self.output_dir, str):
            self.output_dir = Path(self.output_dir)
        self.output_dir = self.output_dir.expanduser().resolve()

        # Enums normalization
        if isinstance(self.device, str):
            self.device = RunDevice(self.device.lower())
        if isinstance(self.compute_type, str):
            self.compute_type = ComputePrecision(self.compute_type.lower())

        # Bounds validation
        if not (1 <= self.beam_size <= 10):
            raise ValueError(f"beam_size must be between 1 and 10, got {self.beam_size}")
        if self.batch_size is not None:
            if self.batch_size <= 0:
                self.batch_size = None  # Non-positive values signify AUTO mode
            elif self.batch_size > 128:
                raise ValueError(f"batch_size cannot exceed 128, got {self.batch_size}")
        if not (0.10 <= self.gpu_memory_cap <= 0.95):
            raise ValueError(f"gpu_memory_cap must be between 0.10 and 0.95, got {self.gpu_memory_cap}")
        if not (0.0 <= self.vad_threshold <= 1.0):
            raise ValueError(f"vad_threshold must be between 0.0 and 1.0, got {self.vad_threshold}")
        if self.min_duration < 0.0 or self.max_duration <= self.min_duration:
            raise ValueError(f"Invalid duration bounds: [{self.min_duration}, {self.max_duration}]")

        # Format validation
        valid_formats = {"json", "srt", "txt"}
        clean_formats = []
        for fmt in self.export_formats:
            cleaned = fmt.lower().strip()
            if cleaned not in valid_formats:
                raise ValueError(f"Unsupported format '{fmt}'. Choose from {valid_formats}")
            clean_formats.append(cleaned)
        self.export_formats = clean_formats
