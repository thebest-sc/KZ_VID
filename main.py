print("KZ VID BASLATILIYOR...")

import tkinter as tk
from ui.app import KZVIDApp

print("Arayuz yukleniyor...")

root = tk.Tk()
app = KZVIDApp(root)

print("Pencere aciliyor...")
root.mainloop()