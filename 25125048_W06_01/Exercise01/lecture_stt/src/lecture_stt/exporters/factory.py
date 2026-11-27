from typing import Dict, List, Type

from lecture_stt.core.exceptions import ExportError
from lecture_stt.core.interfaces import IExporter
from lecture_stt.exporters.json_exporter import JsonExporter
from lecture_stt.exporters.srt_exporter import SrtExporter
from lecture_stt.exporters.txt_exporter import TxtExporter


class ExporterFactory:
    """Factory to map requested format tags to concrete IExporter instances."""

    _REGISTRY: Dict[str, Type[IExporter]] = {
        "json": JsonExporter,
        "srt": SrtExporter,
        "txt": TxtExporter,
    }

    @classmethod
    def get_exporters(cls, formats: List[str]) -> List[IExporter]:
        instances = []
        for fmt in formats:
            key = fmt.lower().strip()
            if key not in cls._REGISTRY:
                raise ExportError(f"Unsupported format '{fmt}'. Registered: {list(cls._REGISTRY.keys())}")
            instances.append(cls._REGISTRY[key]())
        return instances
