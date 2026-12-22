
import tkinter as tk


class PromptInput:
    def __init__(self, parent, on_generate):
        self.on_generate = on_generate

        self.frame = tk.Frame(parent, bg="#171923")
        self.frame.pack(fill="x", padx=30, pady=15)

        self.textbox = tk.Text(
            self.frame,
            height=4,
            bg="#252938",
            fg="white",
            insertbackground="white",
            font=("Segoe UI", 11),
            relief="flat",
            wrap="word",
            padx=12,
            pady=10
        )
        self.textbox.pack(fill="x", pady=(0, 10))

        self.button = tk.Button(
            self.frame,
            text="Video oluştur",
            command=self.generate,
            bg="#2563EB",
            fg="white",
            relief="flat",
            font=("Segoe UI", 11, "bold"),
            padx=20,
            pady=10
        )
        self.button.pack(side="right")

    def generate(self):
        prompt = self.textbox.get("1.0", "end").strip()

        if prompt:
            self.on_generate(prompt)
