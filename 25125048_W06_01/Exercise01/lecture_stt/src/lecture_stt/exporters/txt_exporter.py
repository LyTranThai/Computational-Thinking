from pathlib import Path
from typing import List

from lecture_stt.core.entities import SpeechSegment
from lecture_stt.core.exceptions import ExportError
from lecture_stt.core.interfaces import IExporter


class TxtExporter(IExporter):
    """
    Exports SpeechSegments to a clean, human-readable plain text file.
    """

    @property
    def format_extension(self) -> str:
        return "txt"

    def export(self, segments: List[SpeechSegment], output_dir: Path, base_name: str) -> Path:
        try:
            output_dir.mkdir(parents=True, exist_ok=True)
            target_path = output_dir / f"{base_name}.txt"

            lines = [seg.text for seg in segments if seg.text.strip()]
            content = "\n\n".join(lines)

            with open(target_path, "w", encoding="utf-8") as f:
                f.write(content + "\n")

            return target_path
        except Exception as e:
            raise ExportError(f"Failed to export TXT transcript: {e}") from e
