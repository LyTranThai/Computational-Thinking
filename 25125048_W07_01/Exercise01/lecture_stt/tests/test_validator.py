import struct
import tempfile
import unittest
import wave
from pathlib import Path

from lecture_stt.core.exceptions import MediaValidationError
from lecture_stt.pipeline.validator import MediaValidator


class TestMediaValidator(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.temp_path = Path(self.temp_dir.name)

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_validator_missing_file(self):
        validator = MediaValidator()
        missing_file = self.temp_path / "does_not_exist.mp4"
        with self.assertRaises(MediaValidationError):
            validator.validate(missing_file)

    def test_validator_empty_file(self):
        validator = MediaValidator()
        empty_file = self.temp_path / "empty.mp4"
        empty_file.touch()
        with self.assertRaises(MediaValidationError):
            validator.validate(empty_file)

    def test_validator_relaxed_allows_short_audio(self):
        wav_path = self.temp_path / "test.wav"
        with wave.open(str(wav_path), "wb") as wf:
            wf.setnchannels(1)
            wf.setsampwidth(2)
            wf.setframerate(16000)
            samples = [int(500 * (i % 20) / 20) for i in range(16000)]
            wf.writeframes(struct.pack(f"<{len(samples)}h", *samples))

        validator = MediaValidator(strict=False)
        report = validator.validate(wav_path)
        self.assertTrue(report.is_valid)
        self.assertGreater(report.duration, 0.0)


if __name__ == "__main__":
    unittest.main()
