
import torch
import os

from diffusers import DiffusionPipeline


class KZVisualGenerator:

    def __init__(self):

        print("KZ VID: Loading Visual Generator...")

        self.device = "cpu"

        self.pipeline = DiffusionPipeline.from_pretrained(
            "segmind/tiny-sd",
            torch_dtype=torch.float32
        )

        self.pipeline = self.pipeline.to(self.device)

        self.pipeline.enable_attention_slicing()

        print("KZ Visual Generator ready!")

    def generate(
        self,
        prompt,
        output_path="output/frame_001.png"
    ):

        print("KZ VID: Generating image...")

        result = self.pipeline(
            prompt=prompt,
            num_inference_steps=20,
            guidance_scale=7.5
        )

        image = result.images[0]

        os.makedirs(
            os.path.dirname(output_path),
            exist_ok=True
        )

        image.save(output_path)

        print("Image saved:", output_path)

        return image
