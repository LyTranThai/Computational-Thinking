import tempfile
import time
from pathlib import Path
from typing import Optional

from lecture_stt.config import PipelineConfig
from lecture_stt.core.entities import PipelineResult
from lecture_stt.core.interfaces import IAudioExtractor, IASREngine, IMediaValidator
from lecture_stt.engines.factory import ASREngineFactory
from lecture_stt.exporters.factory import ExporterFactory
from lecture_stt.pipeline.audio_extractor import FFmpegAudioExtractor
from lecture_stt.pipeline.validator import MediaValidator


class STTPipeline:
    """
    Master pipeline orchestrator for Speech-to-Text extraction.
    Follows Clean Architecture: orchestrates validation, audio demuxing, model inference, and exporting.
    """

    def __init__(
        self,
        config: PipelineConfig,
        validator: Optional[IMediaValidator] = None,
        audio_extractor: Optional[IAudioExtractor] = None,
        engine: Optional[IASREngine] = None,
    ):
        self.config = config
        self.validator = validator or MediaValidator(
            min_duration=config.min_duration,
            max_duration=config.max_duration,
            strict=config.strict_validation,
        )
        self.audio_extractor = audio_extractor or FFmpegAudioExtractor()
        self.engine = engine or ASREngineFactory.create_engine(config)
        self.exporters = ExporterFactory.get_exporters(config.export_formats)

    def run(self) -> PipelineResult:
        start_time = time.perf_counter()
        input_path = self.config.file_path
        base_stem = input_path.stem

        print(f"[*] Ingesting: {input_path.name}")

        # Step 1: Pre-inference validation gate
        report = self.validator.validate(input_path)
        print(f"[+] Container check passed (Duration: {report.duration:.1f}s, Sample Rate: {report.sample_rate}Hz)")

        # Step 2: Audio extraction & conditioning in isolated temporary storage
        with tempfile.TemporaryDirectory(prefix="stt_") as temp_dir:
            temp_wav = Path(temp_dir) / f"{base_stem}_16k.wav"
            print("[*] Demuxing and conditioning audio to 16kHz mono PCM...")
            audio_meta = self.audio_extractor.extract_to_pcm(input_path, temp_wav)
            print(f"[+] Audio conditioned: {audio_meta.duration:.1f}s PCM waveform")

            # Step 3: ASR Model Loading & Inference
            print(f"[*] Running speech recognition (Model: {self.config.model_name})...")
            segments = self.engine.transcribe(temp_wav)
            print(f"[+] Transcription complete: {len(segments)} segments extracted.")

        # Step 4: Multi-format Export
        self.config.output_dir.mkdir(parents=True, exist_ok=True)
        exported_files = {}
        for exporter in self.exporters:
            out_file = exporter.export(segments, self.config.output_dir, base_stem)
            exported_files[exporter.format_extension] = out_file
            print(f"[+] Exported [{exporter.format_extension.upper()}]: {out_file.name}")

        elapsed_time = time.perf_counter() - start_time
        audio_duration = audio_meta.duration if audio_meta.duration > 0 else 1.0
        rtf = elapsed_time / audio_duration

        print(f"[*] Pipeline finished in {elapsed_time:.2f}s (Real-Time Factor RTF: {rtf:.3f})")

        return PipelineResult(
            segments=segments,
            processing_time_seconds=elapsed_time,
            audio_duration_seconds=audio_duration,
            real_time_factor=rtf,
            exported_files=exported_files,
        )
