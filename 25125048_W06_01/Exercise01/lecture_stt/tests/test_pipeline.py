import json
import struct
import tempfile
import unittest
import wave
from pathlib import Path

from lecture_stt.config import PipelineConfig
from lecture_stt.engines.mock_engine import MockASREngine
from lecture_stt.pipeline.orchestrator import STTPipeline


class TestPipeline(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.temp_path = Path(self.temp_dir.name)

        # Create a valid 1.0s 16kHz WAV file
        self.wav_path = self.temp_path / "sample.wav"
        with wave.open(str(self.wav_path), "wb") as wf:
            wf.setnchannels(1)
            wf.setsampwidth(2)
            wf.setframerate(16000)
            samples = [int(1000 * (i % 36) / 36) for i in range(16000)]
            wf.writeframes(struct.pack(f"<{len(samples)}h", *samples))

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_pipeline_end_to_end_with_mock(self):
        out_dir = self.temp_path / "output"
        config = PipelineConfig(
            file_path=self.wav_path,
            output_dir=out_dir,
            model_name="mock",
            strict_validation=False,
            export_formats=["json", "srt", "txt"],
        )

        pipeline = STTPipeline(config=config, engine=MockASREngine(config))
        result = pipeline.run()

        # Assertions
        self.assertEqual(len(result.segments), 3)
        self.assertGreater(result.processing_time_seconds, 0.0)
        self.assertGreater(result.audio_duration_seconds, 0.0)

        # Output file presence
        self.assertIn("json", result.exported_files)
        self.assertIn("srt", result.exported_files)
        self.assertIn("txt", result.exported_files)

        json_path = result.exported_files["json"]
        srt_path = result.exported_files["srt"]
        txt_path = result.exported_files["txt"]

        self.assertTrue(json_path.exists())
        self.assertTrue(srt_path.exists())
        self.assertTrue(txt_path.exists())

        # Validate JSON content
        with open(json_path, "r", encoding="utf-8") as f:
            data = json.load(f)
        self.assertEqual(data["version"], "1.0")
        self.assertEqual(data["total_segments"], 3)
        self.assertEqual(len(data["segments"]), 3)
        self.assertIn("words", data["segments"][0])

        # Validate SRT content
        with open(srt_path, "r", encoding="utf-8") as f:
            srt_content = f.read()
        self.assertIn("00:00:00,000 --> 00:00:02,500", srt_content)
        self.assertIn("Welcome to the lecture.", srt_content)

        # Validate TXT content
        with open(txt_path, "r", encoding="utf-8") as f:
            txt_content = f.read()
        self.assertIn("Welcome to the lecture.", txt_content)
        self.assertIn("computational complexity and graph algorithms.", txt_content)


if __name__ == "__main__":
    unittest.main()
