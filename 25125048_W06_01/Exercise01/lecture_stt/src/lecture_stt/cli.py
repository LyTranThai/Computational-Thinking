import argparse
import sys
from pathlib import Path

from lecture_stt import __version__
from lecture_stt.config import ComputePrecision, PipelineConfig, RunDevice
from lecture_stt.core.exceptions import MediaValidationError, STTError
from lecture_stt.core.gpu import GPUManager
from lecture_stt.pipeline.orchestrator import STTPipeline


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="lecture-stt",
        description="Standalone Speech-to-Text CLI Pipeline with Hardware Autotuning & Forward-Compatible Schemas",
    )
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")

    # Core parameters
    parser.add_argument(
        "--file", "-f",
        type=Path,
        required=True,
        help="Path to input audio or video file (e.g., .mp4, .mkv, .wav, .mp3)",
    )
    parser.add_argument(
        "--output-dir", "-o",
        type=Path,
        default=Path("./output"),
        help="Directory to save generated transcripts (default: ./output)",
    )

    # Model & Language parameters
    parser.add_argument(
        "--model", "-m",
        type=str,
        default="large-v3-turbo",
        help="Model name (e.g., large-v3-turbo, small, base, mock) (default: large-v3-turbo)",
    )
    parser.add_argument(
        "--language", "-l",
        type=str,
        default=None,
        help="Spoken language code (e.g., 'en', 'vi'). Default: auto-detection",
    )

    # Efficiency & Hardware Execution parameters
    parser.add_argument(
        "--device",
        type=str,
        choices=[d.value for d in RunDevice],
        default=RunDevice.AUTO.value,
        help="Compute device for inference: auto (detects CUDA), cuda, or cpu (default: auto)",
    )
    parser.add_argument(
        "--compute-type",
        type=str,
        choices=[c.value for c in ComputePrecision],
        default=ComputePrecision.DEFAULT.value,
        help="Quantization precision: default (int8_float16 on CUDA / int8 on CPU), int8, float16 (default: default)",
    )
    parser.add_argument(
        "--beam-size",
        type=int,
        default=5,
        help="Beam size for decoding: 1 for fastest greedy, 5 for high accuracy (default: 5)",
    )
    parser.add_argument(
        "--batch-size", "-b",
        type=int,
        default=None,
        help="Batch size for GPU inference (default: None for auto-tuning capped at --gpu-cap)",
    )
    parser.add_argument(
        "--gpu-cap",
        type=float,
        default=0.60,
        help="Maximum GPU memory utilization fraction ceiling in [0.10, 0.90] (default: 0.60 = 60%%)",
    )

    # Acoustic & Temporal Tuning
    parser.add_argument(
        "--no-vad",
        action="store_true",
        help="Disable Voice Activity Detection (VAD) silence filtering",
    )
    parser.add_argument(
        "--vad-threshold",
        type=float,
        default=0.5,
        help="VAD speech sensitivity threshold in [0.0, 1.0] (default: 0.5)",
    )
    parser.add_argument(
        "--no-word-timestamps",
        action="store_true",
        help="Disable millisecond word-level timestamp alignment",
    )

    # Formatting & Validation options
    parser.add_argument(
        "--formats",
        nargs="+",
        default=["json", "srt", "txt"],
        help="Export formats to generate (choose from: json, srt, txt) (default: json srt txt)",
    )
    parser.add_argument(
        "--strict",
        action="store_true",
        help="Enable strict production validation (enforces 10min-3hr duration, video stream presence, 2GB limit)",
    )

    return parser


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()

    try:
        config = PipelineConfig(
            file_path=args.file,
            output_dir=args.output_dir,
            model_name=args.model,
            language=args.language,
            device=RunDevice(args.device),
            compute_type=ComputePrecision(args.compute_type),
            beam_size=args.beam_size,
            batch_size=args.batch_size,
            gpu_memory_cap=args.gpu_cap,
            vad_filter=not args.no_vad,
            vad_threshold=args.vad_threshold,
            word_timestamps=not args.no_word_timestamps,
            strict_validation=args.strict,
            export_formats=args.formats,
        )

        pipeline = STTPipeline(config)
        result = pipeline.run()

        vram = GPUManager.get_vram_info()
        total_vram = vram["total_mb"]
        used_vram = total_vram - vram["free_mb"]
        print(f"[*] GPU Memory Footprint: {used_vram:.1f} MB / {total_vram:.1f} MB ({used_vram / total_vram * 100:.1f}%)")

    except MediaValidationError as e:
        print(f"\n[SECURITY / VALIDATION ERROR]: {e}", file=sys.stderr)
        sys.exit(1)
    except STTError as e:
        print(f"\n[PIPELINE ERROR]: {e}", file=sys.stderr)
        sys.exit(2)
    except Exception as e:
        print(f"\n[UNEXPECTED ERROR]: {e}", file=sys.stderr)
        sys.exit(3)


if __name__ == "__main__":
    main()
