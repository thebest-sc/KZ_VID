
import torch

from model.text_encoder import KZTextEncoder

print("KZ VID: Testing Text Encoder...")

encoder = KZTextEncoder()

prompt = [
    "A robot walking in a futuristic city"
]

result = encoder(prompt)

print("\nKZ VID TEXT ENCODER")
print("Output shape:", result.shape)
print("Device:", result.device)
print("Encoding successful!")
