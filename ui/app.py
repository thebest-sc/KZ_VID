import tkinter as tk
from tkinter import filedialog, messagebox
import threading
import shutil
import os
import json

from ui.chat import PromptInput
from ui.preview import VideoPreview
from engine.renderer import KZVideoRenderer


SETTINGS_PATH = os.path.join("config", "settings.json")


class KZVIDApp:
    def __init__(self, root):
        self.root = root
        self.root.title("KZ VID Studio")
        self.root.geometry("1100x700")
        self.root.minsize(850, 550)
        self.root.configure(bg="#171923")

        self.renderer = None
        self.current_video = None
        self.generating = False
        self.settings = self.load_settings()

        self.create_ui()

    def load_settings(self):
        defaults = {
            "mode": "local",
            "remote_enabled": False,
            "remote_url": ""
        }

        try:
            if os.path.exists(SETTINGS_PATH):
                with open(SETTINGS_PATH, "r", encoding="utf-8") as file:
                    saved = json.load(file)

                if isinstance(saved, dict):
                    defaults.update(saved)

        except (OSError, json.JSONDecodeError) as error:
            print("Settings error:", error)

        return defaults

    def save_settings(self):
        os.makedirs("config", exist_ok=True)

        with open(SETTINGS_PATH, "w", encoding="utf-8") as file:
            json.dump(
                self.settings,
                file,
                indent=4,
                ensure_ascii=False
            )

    def create_ui(self):
        sidebar = tk.Frame(
            self.root,
            bg="#202331",
            width=220
        )

        sidebar.pack(side="left", fill="y")
        sidebar.pack_propagate(False)

        tk.Label(
            sidebar,
            text="KZ VID",
            bg="#202331",
            fg="#60A5FA",
            font=("Segoe UI", 22, "bold")
        ).pack(pady=(25, 30))

        self.make_button(sidebar, "+ Yeni video", self.new_video, "#2563EB")
        self.make_button(sidebar, "MP4 aç", self.open_video)
        self.make_button(sidebar, "Videoyu kaydet", self.save_video)
        self.make_button(sidebar, "⚙ Ayarlar", self.open_settings)

        tk.Label(
            sidebar,
            text="KZ VID Studio\nLocal / Remote Video Generator",
            bg="#202331",
            fg="#9299AA",
            font=("Segoe UI", 9)
        ).pack(side="bottom", anchor="w", padx=15, pady=20)

        main = tk.Frame(
            self.root,
            bg="#171923"
        )

        main.pack(side="left", fill="both", expand=True)

        tk.Label(
            main,
            text="Video oluştur",
            bg="#171923",
            fg="white",
            font=("Segoe UI", 20, "bold")
        ).pack(anchor="w", padx=30, pady=25)

        preview_frame = tk.Frame(
            main,
            bg="#222635"
        )

        preview_frame.pack(
            fill="both",
            expand=True,
            padx=30
        )

        tk.Label(
            preview_frame,
            text="VIDEO PREVIEW",
            bg="#222635",
            fg="#9299AA",
            font=("Segoe UI", 10, "bold")
        ).pack(pady=15)

        self.preview = VideoPreview(preview_frame)

        self.status = tk.Label(
            main,
            text="Hazır",
            bg="#171923",
            fg="#9299AA"
        )

        self.status.pack(anchor="w", padx=30, pady=5)

        self.prompt_input = PromptInput(
            main,
            self.generate_video
        )

        self.update_mode_status()

    def make_button(self, parent, text, command, color="#303749"):
        tk.Button(
            parent,
            text=text,
            bg=color,
            fg="white",
            relief="flat",
            command=command,
            font=("Segoe UI", 10)
        ).pack(fill="x", padx=15, pady=5, ipady=7)

    def update_mode_status(self):
        if self.settings["mode"] == "remote":
            self.status.config(text="Hazır — Remote GPU modu")
        else:
            self.status.config(text="Hazır — Local modu")

    def open_settings(self):
        dialog = tk.Toplevel(self.root)
        dialog.title("KZ VID Settings")
        dialog.geometry("540x430")
        dialog.resizable(False, False)
        dialog.configure(bg="#202331")
        dialog.transient(self.root)
        dialog.grab_set()

        mode_var = tk.StringVar(
            value=self.settings["mode"]
        )

        enabled_var = tk.BooleanVar(
            value=self.settings["remote_enabled"]
        )

        url_var = tk.StringVar(
            value=self.settings["remote_url"]
        )

        tk.Label(
            dialog,
            text="Generation Settings",
            bg="#202331",
            fg="white",
            font=("Segoe UI", 18, "bold")
        ).pack(anchor="w", padx=25, pady=(22, 15))

        tk.Label(
            dialog,
            text="Üretim modu",
            bg="#202331",
            fg="#D8DEEA"
        ).pack(anchor="w", padx=25)

        modes = tk.Frame(dialog, bg="#202331")
        modes.pack(anchor="w", padx=25, pady=8)

        tk.Radiobutton(
            modes,
            text="Local — bu bilgisayarda üret",
            variable=mode_var,
            value="local",
            bg="#202331",
            fg="white",
            selectcolor="#303749"
        ).pack(anchor="w")

        tk.Radiobutton(
            modes,
            text="Remote — uzak GPU sunucusunda üret",
            variable=mode_var,
            value="remote",
            bg="#202331",
            fg="white",
            selectcolor="#303749"
        ).pack(anchor="w")

        tk.Checkbutton(
            dialog,
            text="Uzak sunucu kullanımını etkinleştiriyorum",
            variable=enabled_var,
            bg="#202331",
            fg="white",
            selectcolor="#303749"
        ).pack(anchor="w", padx=25, pady=12)

        tk.Label(
            dialog,
            text="Sunucu adresi:",
            bg="#202331",
            fg="#D8DEEA"
        ).pack(anchor="w", padx=25)

        tk.Entry(
            dialog,
            textvariable=url_var,
            bg="#303749",
            fg="white",
            insertbackground="white",
            relief="flat"
        ).pack(fill="x", padx=25, pady=8, ipady=7)

        tk.Label(
            dialog,
            text=(
                "Remote modda prompt'un ve üretim isteğinin "
                "sunucuya gönderileceğini unutma. "
                "Güvenilir ve HTTPS kullanan sunucuları tercih et."
            ),
            bg="#202331",
            fg="#FBBF24",
            wraplength=485,
            justify="left"
        ).pack(anchor="w", padx=25, pady=8)

        buttons = tk.Frame(dialog, bg="#202331")
        buttons.pack(side="bottom", fill="x", padx=25, pady=20)

        def save_settings():
            mode = mode_var.get()
            enabled = enabled_var.get()
            url = url_var.get().strip().rstrip("/")

            if mode == "remote":
                if not enabled:
                    messagebox.showwarning(
                        "İzin gerekli",
                        "Remote kullanımı etkinleştirmelisin.",
                        parent=dialog
                    )
                    return

                if not url.startswith(("http://", "https://")):
                    messagebox.showwarning(
                        "Adres gerekli",
                        "Geçerli bir sunucu adresi gir.",
                        parent=dialog
                    )
                    return

            self.settings = {
                "mode": mode,
                "remote_enabled": enabled,
                "remote_url": url
            }

            try:
                self.save_settings()
            except OSError as error:
                messagebox.showerror(
                    "Kayıt hatası",
                    str(error),
                    parent=dialog
                )
                return

            self.renderer = None
            dialog.destroy()
            self.update_mode_status()

        tk.Button(
            buttons,
            text="Bağlantıyı test et",
            command=lambda: self.test_remote(url_var.get()),
            bg="#303749",
            fg="white",
            relief="flat",
            padx=12,
            pady=8
        ).pack(side="left")

        tk.Button(
            buttons,
            text="Kaydet",
            command=save_settings,
            bg="#2563EB",
            fg="white",
            relief="flat",
            padx=20,
            pady=8
        ).pack(side="right")

    def test_remote(self, url):
        url = url.strip().rstrip("/")

        if not url.startswith(("http://", "https://")):
            messagebox.showwarning(
                "Adres gerekli",
                "Önce sunucu adresi gir."
            )
            return

        self.status.config(text="Sunucu kontrol ediliyor...")

        def worker():
            try:
                KZVideoRenderer.test_remote_server(url)
                result = (True, "Sunucu yanıt verdi!")
            except Exception as error:
                result = (False, str(error))

            self.root.after(
                0,
                lambda: self.remote_test_finished(result)
            )

        threading.Thread(
            target=worker,
            daemon=True
        ).start()

    def remote_test_finished(self, result):
        success, message = result

        if success:
            messagebox.showinfo("Bağlantı testi", message)
        else:
            messagebox.showerror("Bağlantı hatası", message)

        self.update_mode_status()

    def generate_video(self, prompt):
        if self.generating:
            return

        remote_mode = (
            self.settings["mode"] == "remote"
            and self.settings["remote_enabled"]
        )

        if remote_mode:
            server = self.settings["remote_url"]

            approved = messagebox.askyesno(
                "Remote üretim onayı",
                f"Prompt şu sunucuya gönderilecek:\n\n"
                f"{server}\n\n"
                "Bu sunucuya güveniyor musun?"
            )

            if not approved:
                return

        self.generating = True
        self.prompt_input.button.config(state="disabled")
        self.status.config(text="Video hazırlanıyor...")

        worker = threading.Thread(
            target=self.video_worker,
            args=(prompt,),
            daemon=True
        )

        worker.start()

    def video_worker(self, prompt):
        try:
            if self.renderer is None:
                self.renderer = KZVideoRenderer(self.settings)

            video_path = self.renderer.generate(prompt)

            self.root.after(
                0,
                lambda: self.generation_finished(video_path)
            )

        except Exception as error:
            message = str(error)

            self.root.after(
                0,
                lambda: self.generation_failed(message)
            )

    def generation_finished(self, video_path):
        self.generating = False
        self.prompt_input.button.config(state="normal")

        self.current_video = video_path
        self.preview.load_video(video_path)

        self.status.config(
            text="Video başarıyla alındı!"
        )

    def generation_failed(self, error):
        self.generating = False
        self.prompt_input.button.config(state="normal")

        self.status.config(text="Hata: " + error[:120])

        print("KZ VID ERROR:", error)

        messagebox.showerror(
            "KZ VID hatası",
            error
        )

    def open_video(self):
        path = filedialog.askopenfilename(
            filetypes=[
                ("MP4 Video", "*.mp4"),
                ("Tüm dosyalar", "*.*")
            ]
        )

        if path:
            self.preview.load_video(path)
            self.current_video = path
            self.status.config(text="Video açıldı.")

    def save_video(self):
        if not self.current_video:
            self.status.config(
                text="Önce bir video oluştur veya aç."
            )
            return

        destination = filedialog.asksaveasfilename(
            defaultextension=".mp4",
            filetypes=[("MP4 Video", "*.mp4")]
        )

        if destination:
            shutil.copy2(
                self.current_video,
                destination
            )

            self.status.config(text="Video kaydedildi.")

    def new_video(self):
        if self.generating:
            self.status.config(
                text="Üretim devam ediyor."
            )
            return

        self.preview.stop()

        self.preview.label.config(
            image="",
            text="Yeni video için hazır."
        )

        self.current_video = None
        self.status.config(text="Yeni video oluşturulabilir.")


if __name__ == "__main__":
    root = tk.Tk()
    app = KZVIDApp(root)
    root.mainloop()