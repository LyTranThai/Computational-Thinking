from lecture_stt.config import PipelineConfig
from lecture_stt.core.interfaces import IASREngine
from lecture_stt.engines.faster_whisper import FasterWhisperEngine
from lecture_stt.engines.mock_engine import MockASREngine


class ASREngineFactory:
    """Factory responsible for instantiating concrete ASR engine strategies."""

    @staticmethod
    def create_engine(config: PipelineConfig) -> IASREngine:
        tag = config.model_name.strip().lower()

        if tag in ("mock", "test", "simulated", "dummy"):
            return MockASREngine(config)

        # Vietnamese fine-tuned models (e.g., VinAI PhoWhisper)
        if "pho" in tag:
            try:
                from lecture_stt.engines.pho_whisper import PhoWhisperEngine
                return PhoWhisperEngine(config)
            except ImportError:
                # If optional transformers package is not installed, fall back to FasterWhisper
                # as FasterWhisper can also load HuggingFace PhoWhisper converted models or standard Whisper
                return FasterWhisperEngine(config)

        # Standard default: Faster-Whisper (supports large-v3-turbo, small, base, etc.)
        return FasterWhisperEngine(config)
