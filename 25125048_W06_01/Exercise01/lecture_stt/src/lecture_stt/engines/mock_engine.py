from pathlib import Path
from typing import List

from lecture_stt.config import PipelineConfig
from lecture_stt.core.entities import SpeechSegment, WordToken
from lecture_stt.core.interfaces import IASREngine


class MockASREngine(IASREngine):
    """
    Mock ASR Engine for fast CI, unit testing, and dry-runs without loading neural weights.
    """

    def __init__(self, config: PipelineConfig):
        self.config = config
        self._loaded = False

    @property
    def is_loaded(self) -> bool:
        return self._loaded

    def load(self) -> None:
        self._loaded = True

    def transcribe(self, audio_path: Path) -> List[SpeechSegment]:
        if not self._loaded:
            self.load()

        # Simulated speech segments representing typical lecture utterances
        simulated_data = [
            (
                "Welcome to the lecture.",
                0.0,
                2.5,
                [("Welcome", 0.0, 0.8), ("to", 0.9, 1.1), ("the", 1.2, 1.4), ("lecture.", 1.5, 2.5)],
            ),
            (
                "Today we explore computational complexity and graph algorithms.",
                2.8,
                7.2,
                [
                    ("Today", 2.8, 3.2),
                    ("we", 3.3, 3.5),
                    ("explore", 3.6, 4.2),
                    ("computational", 4.3, 5.2),
                    ("complexity", 5.3, 6.0),
                    ("and", 6.1, 6.3),
                    ("graph", 6.4, 6.8),
                    ("algorithms.", 6.9, 7.2),
                ],
            ),
            (
                "Notice how the execution time scales with the number of vertices.",
                7.6,
                12.0,
                [
                    ("Notice", 7.6, 8.1),
                    ("how", 8.2, 8.4),
                    ("the", 8.5, 8.7),
                    ("execution", 8.8, 9.4),
                    ("time", 9.5, 9.8),
                    ("scales", 9.9, 10.4),
                    ("with", 10.5, 10.7),
                    ("the", 10.8, 11.0),
                    ("number", 11.1, 11.4),
                    ("of", 11.5, 11.6),
                    ("vertices.", 11.7, 12.0),
                ],
            ),
        ]

        results = []
        for idx, (text, start, end, words_data) in enumerate(simulated_data, start=1):
            words = [
                WordToken(word=w, start=ws, end=we, probability=0.98)
                for w, ws, we in words_data
            ]
            results.append(
                SpeechSegment(
                    id=idx,
                    start_time=start,
                    end_time=end,
                    text=text,
                    words=words,
                    confidence=0.95,
                )
            )

        return results
