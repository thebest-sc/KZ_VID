
from model.visual_generator import KZVisualGenerator

print("KZ VID VISUAL GENERATOR TEST")

generator = KZVisualGenerator()

prompt = (
    "A futuristic blue robot standing "
    "in a cyberpunk city, cinematic lighting"
)

generator.generate(
    prompt,
    "output/frame_001.png"
)

print("VISUAL GENERATOR TEST COMPLETE!")
