
import os
import sys
import shutil
import tempfile
import platform
import threading

from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from starlette.background import BackgroundTask
from pydantic import BaseModel, Field


# Ana KZ_VID klasörünü Python yoluna ekle.
PROJECT_DIR = Path(__file__).resolve().parent.parent

# KZ_VID_SERVER içindeki engine klasörünün
# ana engine paketini gölgelemesini önle.
sys.path.insert(0, str(PROJECT_DIR))

# Ana engine klasörünü paket olarak tanıt.
import types

engine_package = types.ModuleType("engine")
engine_package.__path__ = [
    str(PROJECT_DIR / "engine")
]
engine_package.__package__ = "engine"

sys.modules["engine"] = engine_package

# Renderer
from engine.renderer import KZVideoRenderer


app = FastAPI(
    title="KZ VID Server",
    version="1.0.0"
)

renderer = KZVideoRenderer({
    "mode": "local",
    "remote_enabled": False,
    "remote_url": ""
})

generation_lock = threading.Lock()


class GenerateRequest(BaseModel):
    prompt: str = Field(min_length=1, max_length=1000)


@app.get("/")
def home():
    return {
        "name": "KZ VID Server",
        "status": "online",
        "version": "1.0.0"
    }


@app.get("/health")
def health():
    gpu_available = False
    gpu_name = "GPU bilgisi alınamadı"

    try:
        import torch

        gpu_available = torch.cuda.is_available()

        if gpu_available:
            gpu_name = torch.cuda.get_device_name(0)
        else:
            gpu_name = "CUDA GPU bulunamadı"

    except Exception:
        gpu_name = "GPU bilgisi alınamadı"

    return {
        "status": "ok",
        "gpu_available": gpu_available,
        "gpu_name": gpu_name,
        "platform": platform.system()
    }


@app.post("/generate")
def generate_video(request: GenerateRequest):
    prompt = request.prompt.strip()

    if not prompt:
        raise HTTPException(
            status_code=400,
            detail="Prompt boş olamaz."
        )

    if not generation_lock.acquire(blocking=False):
        raise HTTPException(
            status_code=409,
            detail="Başka bir video üretimi devam ediyor."
        )

    temp_path = None

    try:
        print("KZ VID SERVER: Generation started")

        video_path = renderer.generate(prompt)
        source_path = Path(video_path)

        if not source_path.exists() or source_path.stat().st_size == 0:
            raise RuntimeError("Video dosyası oluşturulamadı.")

        temp_file = tempfile.NamedTemporaryFile(
            suffix=".mp4",
            prefix="kz_vid_",
            delete=False
        )

        temp_path = temp_file.name
        temp_file.close()

        shutil.copy2(source_path, temp_path)

        print("KZ VID SERVER: Generation completed")

        return FileResponse(
            path=temp_path,
            media_type="video/mp4",
            filename="kz_vid_output.mp4",
            background=BackgroundTask(os.remove, temp_path)
        )

    except Exception as error:
        print("KZ VID SERVER ERROR:", error)

        if temp_path and os.path.exists(temp_path):
            try:
                os.remove(temp_path)
            except OSError:
                pass

        raise HTTPException(
            status_code=500,
            detail=str(error)[:1000]
        )

    finally:
        generation_lock.release()


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        app,
        host="127.0.0.1",
        port=8000
    )
