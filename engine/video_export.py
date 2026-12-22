
import cv2
import os
import math


def image_to_video(
    image_path,
    output_path="output/video.mp4",
    duration=5,
    fps=24
):
    image = cv2.imread(image_path)

    if image is None:
        raise FileNotFoundError(
            f"Gorsel bulunamadi: {image_path}"
        )

    os.makedirs(
        os.path.dirname(output_path),
        exist_ok=True
    )

    width = 1280
    height = 720

    image = cv2.resize(
        image,
        (width, height),
        interpolation=cv2.INTER_AREA
    )

    fourcc = cv2.VideoWriter_fourcc(*"mp4v")

    video = cv2.VideoWriter(
        output_path,
        fourcc,
        fps,
        (width, height)
    )

    if not video.isOpened():
        raise RuntimeError("Video dosyasi olusturulamadi!")

    total_frames = duration * fps

    for i in range(total_frames):
        progress = i / max(total_frames - 1, 1)

        zoom = 1.0 + (0.08 * progress)

        new_width = int(width * zoom)
        new_height = int(height * zoom)

        frame = cv2.resize(
            image,
            (new_width, new_height)
        )

        x = (new_width - width) // 2
        y = (new_height - height) // 2

        frame = frame[
            y:y + height,
            x:x + width
        ]

        video.write(frame)

    video.release()

    return output_path
