"""
Domain-specific exceptions for the lecture_stt package.
"""

class STTError(Exception):
    """Base exception for all errors originating within lecture_stt."""
    pass


class MediaValidationError(STTError):
    """Raised when an input file violates container, duration, or security rules."""
    pass


class AudioExtractionError(STTError):
    """Raised when FFmpeg demuxing or conditioning fails."""
    pass


class ASRInferenceError(STTError):
    """Raised when an acoustic model fails during load or inference."""
    pass


class ConfigurationError(STTError):
    """Raised when command-line parameters or runtime configs are invalid."""
    pass


class ExportError(STTError):
    """Raised when serialization or file writing fails."""
    pass
