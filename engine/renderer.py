import json
import os
import urllib.error
import urllib.request

from model.visual_generator import KZVisualGenerator
from engine.video_export import image_to_video


class KZVideoRenderer:

    def __init__(self, settings=None):
        self.settings = settings or {
            "mode": "local",
            "remote_enabled": False,
            "remote_url": ""
        }

        self.visual_generator = None

    @staticmethod
    def test_remote_server(base_url):
        base_url = base_url.strip().rstrip("/")

        request = urllib.request.Request(
            base_url + "/health",
            headers={"User-Agent": "KZ-VID/1.0"},
            method="GET"
        )

        try:
            with urllib.request.urlopen(
                request,
                timeout=8
            ) as response:

                if response.status != 200:
                    raise RuntimeError(
                        f"HTTP {response.status}"
                    )

                data = json.loads(
                    response.read(4096).decode(
                        "utf-8",
                        errors="replace"
                    )
                )

                if data.get("status") != "ok":
                    raise RuntimeError(
                        "Sunucu sağlık kontrolünden geçemedi."
                    )

        except urllib.error.URLError as error:
            raise RuntimeError(
                f"Sunucuya ulaşılamadı: {error}"
            ) from error

    def generate_remote(self, prompt):
        base_url = self.settings["remote_url"].strip().rstrip("/")

        if not base_url.startswith(("http://", "https://")):
            raise ValueError("Geçersiz sunucu adresi.")

        # Düz HTTP yalnızca yerel test için kullanılabilir.
        if base_url.startswith("http://"):
            local_addresses = (
                "http://127.0.0.1",
                "http://localhost"
            )

            if not base_url.startswith(local_addresses):
                raise ValueError(
                    "İnternet üzerindeki sunucular için HTTPS kullan."
                )

        print("KZ VID: Remote generation started...")

        payload = json.dumps({
            "prompt": prompt
        }).encode("utf-8")

        request = urllib.request.Request(
            base_url + "/generate",
            data=payload,
            headers={
                "Content-Type": "application/json",
                "Accept": "video/mp4",
                "User-Agent": "KZ-VID/1.0"
            },
            method="POST"
        )

        os.makedirs("output", exist_ok=True)
        output_path = "output/remote_video.mp4"

        try:
            with urllib.request.urlopen(
                request,
                timeout=3600
            ) as response:

                content_type = response.headers.get(
                    "Content-Type",
                    ""
                ).lower()

                if "application/json" in content_type:
                    detail = response.read(2000).decode(
                        "utf-8",
                        errors="replace"
                    )

                    raise RuntimeError(
                        "Sunucu video yerine hata yanıtı gönderdi: "
                        + detail
                    )

                first_chunk = response.read(1024 * 1024)

                if not first_chunk or b"ftyp" not in first_chunk[:32]:
                    raise RuntimeError(
                        "Sunucu geçerli MP4 göndermedi."
                    )

                with open(output_path, "wb") as file:
                    file.write(first_chunk)

                    while True:
                        chunk = response.read(1024 * 1024)

                        if not chunk:
                            break

                        file.write(chunk)

        except urllib.error.HTTPError as error:
            detail = error.read(2000).decode(
                "utf-8",
                errors="replace"
            )

            raise RuntimeError(
                f"HTTP {error.code}: {detail}"
            ) from error

        except urllib.error.URLError as error:
            raise RuntimeError(
                f"Sunucu bağlantı hatası: {error}"
            ) from error

        except Exception:
            if os.path.exists(output_path):
                os.remove(output_path)
            raise

        print("KZ VID: Remote video received!")

        return output_path

    def generate(self, prompt):
        mode = self.settings.get("mode", "local")

        if mode == "remote":
            if not self.settings.get("remote_enabled"):
                raise PermissionError(
                    "Remote kullanım etkin değil."
                )

            return self.generate_remote(prompt)

        print("KZ VID: Local generation started...")

        os.makedirs("output", exist_ok=True)

        if self.visual_generator is None:
            self.visual_generator = KZVisualGenerator()

        image_path = "output/frame_001.png"

        self.visual_generator.generate(
            prompt,
            image_path
        )

        print("KZ VID: Image generated!")

        video_path = "output/video.mp4"

        image_to_video(
            image_path,
            video_path,
            duration=5,
            fps=24
        )

        print("KZ VID: Local video exported!")

        return video_path