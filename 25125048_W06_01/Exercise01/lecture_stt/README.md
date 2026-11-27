# Lecture STT (Speech-to-Text Pipeline)

Standalone, high-efficiency Speech-to-Text (STT) CLI pipeline designed for lecture media indexing and retrieval.

## Features
- **Clean OOP Architecture:** Decoupled interfaces for ASR backends, audio conditioning, and multi-format exporters.
- **Hardware Autotuning:** Dynamic CUDA detection, INT8/FP16 quantization selection, and CPU fallback.
- **VAD & Word-Level Alignment:** High-precision millisecond timestamps for each word.
- **Multi-Format Exports:** Canonical `speech_segments.json` (Phase 2/3 compatible), standard SubRip (`.srt`), and plain text (`.txt`).
- **Flexible Validation:** Relaxed mode for rapid testing of short audio clips, strict mode for production lecture verification.

## Installation

```bash
# Navigate to the lecture_stt directory
cd lecture_stt

# Install in editable mode
pip install -e .
```

## CLI Usage

```bash
# Basic transcription (auto-detect device, INT8 quantization)
lecture-stt --file path/to/lecture.mp4 --output-dir ./output

# High-efficiency mode (smaller model, greedy decoding)
lecture-stt -f lecture.mp4 -o ./output --model small --beam-size 1 --compute-type int8

# Specify language and custom export formats
lecture-stt -f lecture.mp4 -o ./output --language en --formats json srt

# Mock run (for testing pipeline and exports without downloading weights)
lecture-stt -f lecture.mp4 -o ./output --model mock
```
