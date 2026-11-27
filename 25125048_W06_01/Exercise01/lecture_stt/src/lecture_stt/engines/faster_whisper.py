import datetime
from pathlib import Path
from typing import List, Optional, Tuple

from lecture_stt.config import ComputePrecision, PipelineConfig, RunDevice
from lecture_stt.core.entities import SpeechSegment, WordToken
from lecture_stt.core.exceptions import ASRInferenceError
from lecture_stt.core.gpu import GPUManager, log_gpu_debug
from lecture_stt.core.interfaces import IASREngine


def log_debug(msg: str) -> None:
    now = datetime.datetime.now().strftime("%H:%M:%S.%f")[:-3]
    print(f"[{now}] [ASR-DEBUG] {msg}", flush=True)


class FasterWhisperEngine(IASREngine):
    """
    High-performance ASR engine wrapping CTranslate2 Faster-Whisper.
    Applies automatic GPU/CUDA hardware acceleration with Tensor Core INT8/FP16 quantization.
    Features verbose process tracking to guarantee no audio sections are silently skipped.
    """

    def __init__(self, config: PipelineConfig):
        self.config = config
        self._model = None
        self._batched_pipeline = None
        self._effective_batch_size = 1
        self._active_device = ""
        self._active_compute_type = ""

    @property
    def is_loaded(self) -> bool:
        return self._model is not None

    def _resolve_hardware(self) -> Tuple[str, str]:
        # Delegate hardware introspection and Windows DLL linking to GPUManager
        device, compute_type = GPUManager.resolve_optimal_device(
            requested_device=self.config.device.value,
            requested_compute=self.config.compute_type.value,
        )
        return device, compute_type

    def load(self) -> None:
        if self.is_loaded:
            return

        try:
            from faster_whisper import WhisperModel
        except ImportError as e:
            raise ASRInferenceError(
                "faster-whisper is not installed. Please install dependencies with 'pip install faster-whisper'."
            ) from e

        device, compute_type = self._resolve_hardware()
        self._active_device = device
        self._active_compute_type = compute_type

        # Dynamically auto-tune batch size to hit the GPU memory cap (default 60%)
        self._effective_batch_size = GPUManager.resolve_optimal_batch_size(
            model_name=self.config.model_name,
            compute_type=compute_type,
            requested_batch_size=self.config.batch_size,
            target_memory_fraction=self.config.gpu_memory_cap,
            device=device,
        )

        log_debug(f"Initializing WhisperModel('{self.config.model_name}') on target: "
                  f"device={device}, compute_type={compute_type}, batch_size={self._effective_batch_size}...")

        try:
            self._model = WhisperModel(
                self.config.model_name,
                device=device,
                compute_type=compute_type,
            )
            if device == "cuda" and self._effective_batch_size > 1:
                try:
                    from faster_whisper import BatchedInferencePipeline
                    self._batched_pipeline = BatchedInferencePipeline(model=self._model)
                    log_debug(f"BatchedInferencePipeline activated with batch_size={self._effective_batch_size}.")
                except Exception as b_err:
                    log_debug(f"[BATCH-INIT WARNING]: BatchedInferencePipeline unavailable ({b_err}). Falling back to sequential.")
                    self._batched_pipeline = None
                    self._effective_batch_size = 1

            log_debug(f"Model successfully loaded on {device.upper()} with precision {compute_type}.")
        except Exception as e:
            # Graceful fallback: If CUDA fails (e.g., cuDNN/cuBLAS mismatch), attempt CPU fallback
            if device == "cuda":
                log_debug(f"[HARDWARE FALLBACK]: CUDA initialization encountered error: {e}")
                log_debug("Switching gracefully to CPU execution with INT8 vector quantization...")
                try:
                    self._model = WhisperModel(
                        self.config.model_name,
                        device="cpu",
                        compute_type="int8",
                    )
                    self._active_device = "cpu"
                    self._active_compute_type = "int8"
                    self._batched_pipeline = None
                    self._effective_batch_size = 1
                    log_debug("Model successfully initialized on CPU fallback.")
                    return
                except Exception as cpu_e:
                    raise ASRInferenceError(f"Both CUDA and CPU model initializations failed: {cpu_e}") from cpu_e
            raise ASRInferenceError(
                f"Failed to load Faster-Whisper model '{self.config.model_name}' on {device}: {e}"
            ) from e

    def transcribe(self, audio_path: Path) -> List[SpeechSegment]:
        if not self.is_loaded:
            self.load()

        if not audio_path.exists():
            raise ASRInferenceError(f"Audio file not found for transcription: {audio_path}")

        vad_params = dict(threshold=self.config.vad_threshold) if self.config.vad_filter else None

        log_debug(f"Beginning transcription on audio file: {audio_path.name}")
        log_debug(f"Decoder settings: batch_size={self._effective_batch_size}, beam_size={self.config.beam_size}, "
                  f"vad_filter={self.config.vad_filter}, vad_threshold={self.config.vad_threshold}, "
                  f"word_timestamps={self.config.word_timestamps}")

        try:
            if self._batched_pipeline is not None and self._effective_batch_size > 1:
                # BatchedInferencePipeline requires clip timestamps for long audio when VAD is disabled
                clip_ts = None
                if not self.config.vad_filter:
                    import math
                    import wave
                    try:
                        with wave.open(str(audio_path), "rb") as wf:
                            dur = wf.getnframes() / float(wf.getframerate())
                        if dur >= 30.0:
                            clip_ts = [
                                {"start": float(i), "end": float(min(i + 30.0, dur))}
                                for i in range(0, int(math.ceil(dur)), 30)
                            ]
                    except Exception as clip_err:
                        log_debug(f"Could not compute uniform clip timestamps for no-vad batching: {clip_err}")

                segments_generator, info = self._batched_pipeline.transcribe(
                    str(audio_path),
                    batch_size=self._effective_batch_size,
                    clip_timestamps=clip_ts,
                    language=self.config.language,
                    beam_size=self.config.beam_size,
                    vad_filter=self.config.vad_filter,
                    vad_parameters=vad_params,
                    word_timestamps=self.config.word_timestamps,
                )
            else:
                segments_generator, info = self._model.transcribe(
                    str(audio_path),
                    language=self.config.language,
                    beam_size=self.config.beam_size,
                    vad_filter=self.config.vad_filter,
                    vad_parameters=vad_params,
                    word_timestamps=self.config.word_timestamps,
                )

            detected_lang = getattr(info, "language", self.config.language or "unknown")
            lang_prob = getattr(info, "language_probability", 1.0)
            audio_duration = getattr(info, "duration", 0.0)
            log_debug(f"Audio metadata: detected_language='{detected_lang}' (p={lang_prob:.2f}), "
                      f"total_duration={audio_duration:.2f}s ({audio_duration/60:.2f}m)")

            results: List[SpeechSegment] = []
            last_progress_log = 0.0

            for idx, raw_seg in enumerate(segments_generator, start=1):
                words: List[WordToken] = []
                if raw_seg.words:
                    for w in raw_seg.words:
                        cleaned_word = w.word.strip()
                        if not cleaned_word:
                            continue
                        prob = max(0.0, min(1.0, float(w.probability)))
                        start_t = round(float(w.start), 3)
                        end_t = max(start_t, round(float(w.end), 3))
                        words.append(
                            WordToken(
                                word=cleaned_word,
                                start=start_t,
                                end=end_t,
                                probability=prob,
                            )
                        )

                clean_text = raw_seg.text.strip()
                seg_start = round(float(raw_seg.start), 3)
                seg_end = max(seg_start, round(float(raw_seg.end), 3))
                confidence = round(float(getattr(raw_seg, "avg_logprob", 0.0)), 3)

                # Process tracking: log progress every 15-30 seconds of audio or significant milestones
                progress_pct = (seg_end / audio_duration * 100) if audio_duration > 0 else 0.0
                if (seg_end - last_progress_log >= 30.0) or idx == 1:
                    preview = (clean_text[:40] + "...") if len(clean_text) > 40 else clean_text
                    log_debug(f"Progress: {progress_pct:5.1f}% | Segment #{idx:04d} "
                              f"[{seg_start:7.2f}s -> {seg_end:7.2f}s] (words: {len(words):2d}, conf: {confidence:+.2f}) "
                              f"| \"{preview}\"")
                    last_progress_log = seg_end

                results.append(
                    SpeechSegment(
                        id=idx,
                        start_time=seg_start,
                        end_time=seg_end,
                        text=clean_text,
                        words=words,
                        confidence=confidence,
                    )
                )

            log_debug(f"Transcription finalized: {len(results)} segments extracted across {audio_duration:.2f}s audio.")
            return results

        except Exception as e:
            err_msg = str(e).lower()
            if self._batched_pipeline is not None and any(k in err_msg for k in ("oom", "out of memory", "alloc")):
                log_debug(f"\n[VRAM RECOVERY]: Batch inference failed due to memory constraints ({e}). Falling back to sequential execution...")
                self._batched_pipeline = None
                self._effective_batch_size = 1
                return self.transcribe(audio_path)
            if self._active_device == "cuda" and any(k in err_msg for k in ("cublas", "cudnn", "cuda")):
                log_debug(f"\n[HARDWARE RECOVERY]: CUDA execution failed ({e}). Auto-recovering via CPU INT8 fallback...")
                from faster_whisper import WhisperModel
                self._model = WhisperModel(self.config.model_name, device="cpu", compute_type="int8")
                self._active_device = "cpu"
                self._active_compute_type = "int8"
                self._batched_pipeline = None
                self._effective_batch_size = 1
                return self.transcribe(audio_path)
            raise ASRInferenceError(f"Transcription failed: {e}") from e
