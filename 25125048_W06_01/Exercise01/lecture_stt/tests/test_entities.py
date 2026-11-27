import unittest
from lecture_stt.core.entities import SpeechSegment, WordToken


class TestEntities(unittest.TestCase):
    def test_word_token_valid(self):
        token = WordToken(word="lecture", start=1.2, end=1.8, probability=0.95)
        self.assertEqual(token.word, "lecture")
        self.assertEqual(token.start, 1.2)
        self.assertEqual(token.end, 1.8)
        self.assertEqual(token.probability, 0.95)
        self.assertEqual(token.to_dict()["word"], "lecture")

    def test_word_token_invalid_timestamps(self):
        with self.assertRaises(ValueError):
            WordToken(word="bad", start=2.5, end=1.0, probability=0.9)

    def test_word_token_invalid_probability(self):
        with self.assertRaises(ValueError):
            WordToken(word="bad", start=1.0, end=2.0, probability=1.5)

    def test_speech_segment_valid(self):
        tokens = [
            WordToken(word="hello", start=0.0, end=0.5, probability=0.99),
            WordToken(word="world", start=0.6, end=1.0, probability=0.97),
        ]
        seg = SpeechSegment(
            id=1,
            start_time=0.0,
            end_time=1.0,
            text="hello world",
            words=tokens,
            confidence=0.98,
        )
        self.assertEqual(seg.id, 1)
        self.assertEqual(seg.duration, 1.0)
        self.assertEqual(len(seg.words), 2)
        d = seg.to_dict()
        self.assertEqual(d["text"], "hello world")
        self.assertEqual(len(d["words"]), 2)

    def test_speech_segment_invalid_interval(self):
        with self.assertRaises(ValueError):
            SpeechSegment(
                id=1,
                start_time=5.0,
                end_time=3.0,
                text="invalid",
            )


if __name__ == "__main__":
    unittest.main()
