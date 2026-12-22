import platform
import torch


def detect_hardware():
    info = {
        "os": platform.system(),
        "cpu": platform.processor() or "Bilinmiyor",
        "gpu": "Algılanamadı",
        "gpu_type": "unknown",
        "vram_gb": 0,
        "cuda": False,
        "profile": "CPU"
    }

    if not torch.cuda.is_available():
        info["profile"] = "CPU MODE"
        return info

    try:
        gpu_name = torch.cuda.get_device_name(0)
        gpu_memory = torch.cuda.get_device_properties(0).total_memory
        vram_gb = round(gpu_memory / (1024 ** 3), 1)

        info["gpu"] = gpu_name
        info["gpu_type"] = "NVIDIA CUDA"
        info["vram_gb"] = vram_gb
        info["cuda"] = True

        if vram_gb < 8:
            profile = "LOW VRAM GPU"
        elif vram_gb < 12:
            profile = "MID VRAM GPU"
        elif vram_gb < 24:
            profile = "HIGH VRAM GPU"
        else:
            profile = "ULTRA VRAM GPU"

        info["profile"] = profile

    except Exception as error:
        info["error"] = str(error)

    return info


if __name__ == "__main__":
    hardware = detect_hardware()

    print("\n==============================")
    print("       KZ VID HARDWARE")
    print("==============================")

    for key, value in hardware.items():
        print(f"{key}: {value}")

    print("==============================")