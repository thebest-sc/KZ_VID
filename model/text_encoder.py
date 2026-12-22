
import torch
import torch.nn as nn

from transformers import CLIPTokenizer, CLIPTextModel


class KZTextEncoder(nn.Module):

    def __init__(
        self,
        model_name="openai/clip-vit-base-patch32"
    ):
        super().__init__()

        print("KZ Text Encoder loading...")

        self.tokenizer = CLIPTokenizer.from_pretrained(
            model_name
        )

        self.encoder = CLIPTextModel.from_pretrained(
            model_name
        )

        self.encoder.eval()

        print("KZ Text Encoder ready!")

    def forward(self, prompts):

        tokens = self.tokenizer(
            prompts,
            padding="max_length",
            truncation=True,
            max_length=77,
            return_tensors="pt"
        )

        device = next(self.encoder.parameters()).device

        tokens = {
            key: value.to(device)
            for key, value in tokens.items()
        }

        with torch.no_grad():

            output = self.encoder(**tokens)

        return output.last_hidden_state
