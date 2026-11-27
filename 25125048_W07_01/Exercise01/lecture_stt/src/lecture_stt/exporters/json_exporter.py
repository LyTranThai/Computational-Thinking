import json
from pathlib import Path
from typing import List

from lecture_stt.core.entities import SpeechSegment
from lecture_stt.core.exceptions import ExportError
from lecture_stt.core.interfaces import IExporter


class JsonExporter(IExporter):
    """
    Exports SpeechSegments to canonical JSON format.
    Guarantees structural schema compliance for downstream Phase 2 and Phase 3 indexing.
    """

    @property
    def format_extension(self) -> str:
        return "json"

    def export(self, segments: List[SpeechSegment], output_dir: Path, base_name: str) -> Path:
        try:
            output_dir.mkdir(parents=True, exist_ok=True)
            target_path = output_dir / f"{base_name}.json"

            payload = {
                "version": "1.0",
                "total_segments": len(segments),
                "segments": [seg.to_dict() for seg in segments],
            }

            with open(target_path, "w", encoding="utf-8") as f:
                json.dump(payload, f, indent=2, ensure_ascii=False)

            return target_path
        except Exception as e:
            raise ExportError(f"Failed to export JSON transcript: {e}") from e
