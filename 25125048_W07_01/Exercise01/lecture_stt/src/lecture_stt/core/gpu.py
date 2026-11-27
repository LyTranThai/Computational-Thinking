"""
GPU Runtime Manager & Hardware Introspection for lecture_stt.

Handles:
1. Windows-specific DLL registration (os.add_dll_directory) for NVIDIA cuBLAS / cuDNN.
2. Hardware introspection (CUDA device count, GPU device name, VRAM availability).
3. Compute precision selection (int8_float16 Tensor Core acceleration).
4. Verbose process tracking and debug logging to prevent silent failures.
"""

import ctypes
import datetime
import os
import subprocess
import sys
from pathlib import Path
from typing import Dict, List, Optional, Tuple


def log_gpu_debug(msg: str) -> None:
    now = datetime.datetime.now().strftime("%H:%M:%S.%f")[:-3]
    print(f"[{now}] [GPU-DEBUG] {msg}", flush=True)


class GPUManager:
    """Manages CUDA device discovery, Windows DLL linking, and precision auto-tuning."""

    _configured: bool = False
    _dll_handles: List[object] = []

    @classmethod
    def configure_runtime_environment(cls) -> None:
        """
        Configures Windows dynamic DLL search paths for CTranslate2 / CUDA 12.
        Must be called prior to importing or initializing CTranslate2 models.
        """
        if cls._configured:
            return

        log_gpu_debug("Configuring runtime environment for CUDA acceleration...")

        # Potential locations for cuBLAS and cuDNN DLLs on Windows
        candidate_paths: List[Path] = []

        # 1. Check Python virtual environment site-packages for pip nvidia-* packages
        venv_dir = Path(sys.prefix)
        site_packages = venv_dir / "Lib" / "site-packages"
        if site_packages.exists():
            nvidia_dir = site_packages / "nvidia"
            if nvidia_dir.exists():
                for sub in ("cublas", "cudnn", "cuda_nvrtc", "cuda_runtime"):
                    bin_dir = nvidia_dir / sub / "bin"
                    if bin_dir.exists():
                        candidate_paths.append(bin_dir)

        # 2. Check System CUDA_PATH or standard NVIDIA toolkit directories
        cuda_path_env = os.environ.get("CUDA_PATH")
        if cuda_path_env:
            candidate_paths.append(Path(cuda_path_env) / "bin")

        standard_cuda_root = Path(r"C:\Program Files\NVIDIA GPU Computing Toolkit\CUDA")
        if standard_cuda_root.exists():
            for v_dir in standard_cuda_root.glob("v*"):
                bin_dir = v_dir / "bin"
                if bin_dir.exists():
                    candidate_paths.append(bin_dir)

        # 3. Register found DLL directories
        added_count = 0
        for p in candidate_paths:
            resolved = p.resolve()
            if resolved.exists():
                # Add to PATH for legacy subprocesses
                os.environ["PATH"] = str(resolved) + os.pathsep + os.environ.get("PATH", "")

                # Python 3.8+ Windows explicit DLL directory registration
                if hasattr(os, "add_dll_directory"):
                    try:
                        handle = os.add_dll_directory(str(resolved))
                        cls._dll_handles.append(handle)
                        added_count += 1
                        log_gpu_debug(f"Registered DLL directory: {resolved}")
                    except Exception as e:
                        log_gpu_debug(f"Could not register DLL path {resolved}: {e}")

        log_gpu_debug(f"DLL configuration completed. Registered {added_count} CUDA library paths.")
        cls._configured = True

    @classmethod
    def get_cuda_status(cls) -> Dict[str, object]:
        """
        Introspects system for active CUDA devices and CTranslate2 support.
        """
        cls.configure_runtime_environment()

        status: Dict[str, object] = {
            "cuda_available": False,
            "device_count": 0,
            "device_name": "None",
            "recommended_compute": "int8",
        }

        try:
            import ctranslate2
            cuda_count = ctranslate2.get_cuda_device_count()
            status["device_count"] = cuda_count
            if cuda_count > 0:
                status["cuda_available"] = True
                status["recommended_compute"] = "int8_float16"
                log_gpu_debug(f"CTranslate2 detected {cuda_count} active CUDA device(s).")
            else:
                log_gpu_debug("CTranslate2 reports 0 CUDA devices. CPU execution will be used.")
        except Exception as e:
            log_gpu_debug(f"Error checking CTranslate2 CUDA support: {e}")

        # Try to query device name via PyTorch or Windows CIM if available
        if status["cuda_available"]:
            try:
                import torch
                if torch.cuda.is_available():
                    status["device_name"] = torch.cuda.get_device_name(0)
                    log_gpu_debug(f"Primary GPU: {status['device_name']}")
            except ImportError:
                status["device_name"] = "NVIDIA CUDA Device (RTX Series)"

        return status

    @classmethod
    def resolve_optimal_device(cls, requested_device: str, requested_compute: str) -> Tuple[str, str]:
        """
        Resolves the optimal compute device and precision type based on hardware capability.
        """
        cls.configure_runtime_environment()
        status = cls.get_cuda_status()

        if requested_device.lower() in ("cuda", "gpu"):
            if not status["cuda_available"]:
                log_gpu_debug("[WARNING] CUDA requested but unavailable. Falling back to CPU.")
                return "cpu", "int8"
            device = "cuda"
        elif requested_device.lower() == "cpu":
            return "cpu", "int8" if requested_compute == "default" else requested_compute
        else:  # AUTO
            device = "cuda" if status["cuda_available"] else "cpu"

        if requested_compute == "default":
            compute = "int8_float16" if device == "cuda" else "int8"
        else:
            compute = requested_compute

        log_gpu_debug(f"Resolved execution target: device='{device}', compute_type='{compute}'")
        return device, compute

    @classmethod
    def get_vram_info(cls) -> Dict[str, float]:
        """
        Introspects GPU VRAM (Total and Free memory in Megabytes).
        Uses nvcuda.dll Driver API on Windows, falling back to nvidia-smi if necessary.
        """
        cls.configure_runtime_environment()
        vram_info = {"total_mb": 4096.0, "free_mb": 3500.0, "source": "fallback"}

        # Attempt 1: Direct nvcuda.dll driver call
        try:
            cuda = ctypes.CDLL("nvcuda.dll")
            if cuda.cuInit(0) == 0:
                dev = ctypes.c_int()
                if cuda.cuDeviceGet(ctypes.byref(dev), 0) == 0:
                    ctx = ctypes.c_void_p()
                    if cuda.cuCtxCreate_v2(ctypes.byref(ctx), 0, dev) == 0:
                        free_b = ctypes.c_size_t()
                        total_b = ctypes.c_size_t()
                        if cuda.cuMemGetInfo_v2(ctypes.byref(free_b), ctypes.byref(total_b)) == 0:
                            vram_info = {
                                "free_mb": round(free_b.value / (1024 * 1024), 1),
                                "total_mb": round(total_b.value / (1024 * 1024), 1),
                                "source": "nvcuda.dll",
                            }
                        cuda.cuCtxDestroy_v2(ctx)
                        return vram_info
        except Exception as e:
            log_gpu_debug(f"Direct nvcuda.dll memory query failed: {e}")

        # Attempt 2: nvidia-smi CLI
        try:
            res = subprocess.run(
                ["nvidia-smi", "--query-gpu=memory.total,memory.free", "--format=csv,nounits,noheader"],
                capture_output=True,
                text=True,
                check=True,
                timeout=2,
            )
            line = res.stdout.strip().split("\n")[0]
            total_str, free_str = [x.strip() for x in line.split(",")]
            vram_info = {
                "total_mb": float(total_str),
                "free_mb": float(free_str),
                "source": "nvidia-smi",
            }
            return vram_info
        except Exception as e:
            log_gpu_debug(f"nvidia-smi memory query fallback failed: {e}")

        return vram_info

    @classmethod
    def get_model_vram_profile(cls, model_name: str, compute_type: str) -> Tuple[float, float]:
        """
        Estimates (base_weight_mb, activation_mb_per_batch_item) for a given Whisper model.
        Returns conservative upper bounds based on CTranslate2 quantized memory profiles.
        """
        clean_name = model_name.lower().replace("openai/", "").replace(".en", "").strip()
        is_int8 = "int8" in compute_type.lower()

        # Base weights in MB (int8 vs float16)
        if "tiny" in clean_name:
            base_mb = 50.0 if is_int8 else 75.0
            act_mb = 12.0
        elif "base" in clean_name:
            base_mb = 100.0 if is_int8 else 145.0
            act_mb = 20.0
        elif "small" in clean_name:
            base_mb = 350.0 if is_int8 else 480.0
            act_mb = 35.0
        elif "medium" in clean_name:
            base_mb = 1100.0 if is_int8 else 1500.0
            act_mb = 85.0
        elif "turbo" in clean_name:  # large-v3-turbo
            base_mb = 1200.0 if is_int8 else 1600.0
            act_mb = 90.0
        elif "large" in clean_name:
            base_mb = 1600.0 if is_int8 else 3000.0
            act_mb = 110.0
        else:
            base_mb = 400.0
            act_mb = 40.0

        return base_mb, act_mb

    @classmethod
    def resolve_optimal_batch_size(
        cls,
        model_name: str,
        compute_type: str,
        requested_batch_size: Optional[int] = None,
        target_memory_fraction: float = 0.60,
        device: str = "cuda",
    ) -> int:
        """
        Calculates safe batch size ensuring total GPU VRAM stays capped at target_memory_fraction (default 60%).
        On CPU, batch size is always 1.
        """
        if device.lower() != "cuda":
            return 1

        vram = cls.get_vram_info()
        total_vram = vram["total_mb"]
        free_vram = vram["free_mb"]

        # Target memory cap in MB (e.g. 60% of 4096MB = 2457.6 MB)
        target_max_vram = total_vram * target_memory_fraction
        # Cannot exceed currently available free memory with safety buffer
        effective_budget = min(target_max_vram, free_vram * 0.90)

        base_mb, act_mb = cls.get_model_vram_profile(model_name, compute_type)

        if base_mb >= effective_budget:
            log_gpu_debug(
                f"[VRAM-ALERT] Model '{model_name}' base footprint ({base_mb:.0f}MB) approaches or exceeds "
                f"target cap ({effective_budget:.0f}MB). Restricting batch size to 1."
            )
            return 1

        available_for_batching = effective_budget - base_mb
        calculated_batch = int(available_for_batching // act_mb)

        # Upper limit bounds per model family for numerical stability
        max_batch_bound = 32 if any(k in model_name.lower() for k in ("tiny", "base", "small")) else 16
        calculated_batch = max(1, min(calculated_batch, max_batch_bound))

        if requested_batch_size is not None and requested_batch_size > 0:
            est_vram = base_mb + (requested_batch_size * act_mb)
            est_pct = (est_vram / total_vram) * 100
            if est_vram > target_max_vram:
                log_gpu_debug(
                    f"[VRAM-CAP WARNING] Requested batch_size={requested_batch_size} estimated to consume "
                    f"{est_vram:.0f}MB ({est_pct:.1f}%), exceeding the {target_memory_fraction*100:.0f}% cap "
                    f"({target_max_vram:.0f}MB). Clamping batch size to {calculated_batch}."
                )
                return calculated_batch
            else:
                log_gpu_debug(
                    f"Honoring explicit batch_size={requested_batch_size} "
                    f"(Estimated VRAM: {est_vram:.0f}MB / {est_pct:.1f}%)."
                )
                return requested_batch_size

        est_vram = base_mb + (calculated_batch * act_mb)
        est_pct = (est_vram / total_vram) * 100
        log_gpu_debug(
            f"Auto-tuned batch_size={calculated_batch} for '{model_name}' "
            f"(Cap: {target_memory_fraction*100:.0f}%, Target Max: {target_max_vram:.0f}MB, "
            f"Est VRAM: {est_vram:.0f}MB / {est_pct:.1f}%)."
        )
        return calculated_batch
