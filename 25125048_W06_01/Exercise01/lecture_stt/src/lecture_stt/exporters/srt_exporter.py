from pathlib import Path
from typing import List

from lecture_stt.core.entities import SpeechSegment
from lecture_stt.core.exceptions import ExportError
from lecture_stt.core.interfaces import IExporter


def format_timestamp_srt(seconds: float) -> str:
    """Convert float seconds to SRT time string: HH:MM:SS,mmm"""
    millis = int(round((seconds - int(seconds)) * 1000))
    total_seconds = int(seconds)
    secs = total_seconds % 60
    total_minutes = total_seconds // 60
    mins = total_minutes % 60
    hours = total_minutes // 60
    return f"{hours:02d}:{mins:02d}:{secs:02d},{millis:03d}"


class SrtExporter(IExporter):
    """
    Exports SpeechSegments to standard SubRip (.srt) subtitle format.
    """

    @property
    def format_extension(self) -> str:
        return "srt"

    def export(self, segments: List[SpeechSegment], output_dir: Path, base_name: str) -> Path:
        try:
            output_dir.mkdir(parents=True, exist_ok=True)
            target_path = output_dir / f"{base_name}.srt"

            lines = []
            for seg in segments:
                start_str = format_timestamp_srt(seg.start_time)
                end_str = format_timestamp_srt(seg.end_time)
                lines.append(f"{seg.id}")
                lines.append(f"{start_str} --> {end_str}")
                lines.append(f"{seg.text}\n")

            with open(target_path, "w", encoding="utf-8") as f:
                f.write("\n".join(lines))

            return target_path
        except Exception as e:
            raise ExportError(f"Failed to export SRT subtitles: {e}") from e
