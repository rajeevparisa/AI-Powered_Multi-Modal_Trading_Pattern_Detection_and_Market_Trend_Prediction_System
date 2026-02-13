import torch
import torch.nn as nn

class TransformerModel(nn.Module):
    def __init__(
        self,
        input_dim=23,
        d_model=128,
        nhead=8,
        num_layers=3,
        num_classes=3,
        dropout=0.1
    ):
        super().__init__()

        self.embedding = nn.Linear(input_dim, d_model)

        encoder_layer = nn.TransformerEncoderLayer(
            d_model=d_model,
            nhead=nhead,
            dropout=dropout,
            batch_first=True
        )

        self.encoder = nn.TransformerEncoder(
            encoder_layer,
            num_layers=num_layers
        )

        self.fc = nn.Linear(d_model, num_classes)

    def forward(self, x):
        # x shape: (batch, seq_len, input_dim)
        x = self.embedding(x)
        x = self.encoder(x)
        x = x.mean(dim=1)      # Global temporal pooling
        return self.fc(x)
