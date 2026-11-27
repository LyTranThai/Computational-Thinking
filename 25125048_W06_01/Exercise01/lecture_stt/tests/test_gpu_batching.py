import unittest
from pathlib import Path

from lecture_stt.config import PipelineConfig, RunDevice
from lecture_stt.core.gpu import GPUManager


class TestGPUBatching(unittest.TestCase):
    def test_config_batch_and_cap_defaults(self):
        cfg = PipelineConfig(file_path=Path("dummy.wav"))
        self.assertIsNone(cfg.batch_size)
        self.assertEqual(cfg.gpu_memory_cap, 0.60)

    def test_config_batch_normalization(self):
        cfg = PipelineConfig(file_path=Path("dummy.wav"), batch_size=0)
        self.assertIsNone(cfg.batch_size)

        cfg_neg = PipelineConfig(file_path=Path("dummy.wav"), batch_size=-5)
        self.assertIsNone(cfg_neg.batch_size)

        cfg_valid = PipelineConfig(file_path=Path("dummy.wav"), batch_size=16)
        self.assertEqual(cfg_valid.batch_size, 16)

    def test_config_invalid_batch_and_cap(self):
        with self.assertRaises(ValueError):
            PipelineConfig(file_path=Path("dummy.wav"), batch_size=200)

        with self.assertRaises(ValueError):
            PipelineConfig(file_path=Path("dummy.wav"), gpu_memory_cap=0.05)

        with self.assertRaises(ValueError):
            PipelineConfig(file_path=Path("dummy.wav"), gpu_memory_cap=0.99)

    def test_vram_info_query(self):
        info = GPUManager.get_vram_info()
        self.assertIn("total_mb", info)
        self.assertIn("free_mb", info)
        self.assertGreater(info["total_mb"], 0)
        self.assertGreater(info["free_mb"], 0)

    def test_model_vram_profile(self):
        base_s, act_s = GPUManager.get_model_vram_profile("small", "int8_float16")
        self.assertEqual(base_s, 350.0)
        self.assertEqual(act_s, 35.0)

        base_t, act_t = GPUManager.get_model_vram_profile("large-v3-turbo", "int8_float16")
        self.assertEqual(base_t, 1200.0)
        self.assertEqual(act_t, 90.0)

    def test_batch_resolution_cpu(self):
        # On CPU, batch size must always lock to 1
        bs = GPUManager.resolve_optimal_batch_size(
            model_name="small",
            compute_type="int8",
            requested_batch_size=16,
            device="cpu",
        )
        self.assertEqual(bs, 1)

    def test_batch_resolution_cuda_auto(self):
        bs_small = GPUManager.resolve_optimal_batch_size(
            model_name="small",
            compute_type="int8_float16",
            requested_batch_size=None,
            target_memory_fraction=0.60,
            device="cuda",
        )
        self.assertGreaterEqual(bs_small, 1)
        self.assertLessEqual(bs_small, 32)

        bs_turbo = GPUManager.resolve_optimal_batch_size(
            model_name="large-v3-turbo",
            compute_type="int8_float16",
            requested_batch_size=None,
            target_memory_fraction=0.60,
            device="cuda",
        )
        self.assertGreaterEqual(bs_turbo, 1)
        self.assertLessEqual(bs_turbo, 16)

    def test_batch_resolution_clamping(self):
        # Requesting 64 on large-v3-turbo should trigger clamping to avoid exceeding 60%
        bs = GPUManager.resolve_optimal_batch_size(
            model_name="large-v3-turbo",
            compute_type="int8_float16",
            requested_batch_size=64,
            target_memory_fraction=0.60,
            device="cuda",
        )
        self.assertLess(bs, 64)


if __name__ == "__main__":
    unittest.main()
