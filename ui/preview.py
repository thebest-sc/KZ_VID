
import tkinter as tk
import cv2
from PIL import Image, ImageTk


class VideoPreview:
    def __init__(self, parent):
        self.parent = parent
        self.label = tk.Label(
            parent,
            text="Video henüz oluşturulmadı",
            bg="#171923",
            fg="#9299AA",
            font=("Segoe UI", 14)
        )
        self.label.pack(expand=True)

        self.cap = None
        self.playing = False
        self.photo = None

    def load_video(self, path):
        self.stop()
        self.cap = cv2.VideoCapture(path)

        if not self.cap.isOpened():
            self.label.config(text="Video açılamadı!")
            return

        self.playing = True
        self.update_frame()

    def update_frame(self):
        if not self.playing or self.cap is None:
            return

        success, frame = self.cap.read()

        if not success:
            self.cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
            self.update_frame()
            return

        frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        image = Image.fromarray(frame)
        image.thumbnail((750, 400))

        self.photo = ImageTk.PhotoImage(image)
        self.label.config(image=self.photo, text="")

        self.parent.after(33, self.update_frame)

    def stop(self):
        self.playing = False

        if self.cap is not None:
            self.cap.release()
            self.cap = None
