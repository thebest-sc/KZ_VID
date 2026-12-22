
import torch
import torch.nn as nn


class KZTemporalEngine(nn.Module):

    def __init__(self, channels=64):
        super().__init__()

        self.motion_encoder = nn.Sequential(
            nn.Conv2d(
                channels * 2,
                channels,
                kernel_size=3,
                padding=1
            ),
            nn.ReLU(),

            nn.Conv2d(
                channels,
                channels,
                kernel_size=3,
                padding=1
            ),
            nn.ReLU()
        )

        self.motion_output = nn.Conv2d(
            channels,
            channels,
            kernel_size=1
        )

    def forward(self, frame_a, frame_b):

        combined = torch.cat(
            [frame_a, frame_b],
            dim=1
        )

        motion = self.motion_encoder(combined)

        result = self.motion_output(motion)

        return result
