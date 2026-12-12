"""RTL hardware-trojan detection GNN (Yasaei et al., TCAD; GNN4TJ / hw2vec).

Default configuration mirrors the authors' released hw2vec trojan model:
GCNConv(37->200) -> ReLU -> dropout -> GCNConv(200->200) -> ReLU -> dropout
-> SAGPooling(ratio 0.8, PyG default GraphConv scorer, tanh gating)
-> global max pool -> Linear(200, 2). Softmax is applied in the loss
(cross_entropy on logits) and in predict_proba.
"""
import torch
import torch.nn as nn
import torch.nn.functional as F
from torch_geometric.nn import GCNConv, SAGPooling, TopKPooling, global_max_pool, global_mean_pool, global_add_pool

READOUTS = {"max": global_max_pool, "mean": global_mean_pool, "sum": global_add_pool}


class TrojanGNN(nn.Module):
    def __init__(self, in_dim=37, num_layers=2, hidden=200, dropout=0.5,
                 pooling="sagpool", pool_ratio=0.8, readout="max", head_layers=1, **_):
        super().__init__()
        self.in_dim, self.dropout = in_dim, dropout
        dims = [in_dim] + [hidden] * num_layers
        # GCNConv defaults: add_self_loops=True, normalize=True (symmetric D^-1/2 (A+I) D^-1/2)
        self.convs = nn.ModuleList(GCNConv(a, b) for a, b in zip(dims[:-1], dims[1:]))
        if pooling == "sagpool":
            self.pool = SAGPooling(hidden, ratio=pool_ratio)      # as called in hw2vec models.py
        elif pooling == "topk":
            self.pool = TopKPooling(hidden, ratio=pool_ratio)     # alternative A1
        else:
            raise ValueError(pooling)
        self.readout = READOUTS[readout]
        if head_layers == 1:
            self.head = nn.Linear(hidden, 2)
        elif head_layers == 2:                                     # alternative A2
            self.head = nn.Sequential(nn.Linear(hidden, hidden), nn.ReLU(), nn.Linear(hidden, 2))
        else:
            raise ValueError(head_layers)

    def forward(self, x_idx, edge_index, batch):
        x = F.one_hot(x_idx, num_classes=self.in_dim).float()
        for conv in self.convs:
            x = F.dropout(F.relu(conv(x, edge_index)), p=self.dropout, training=self.training)
        x, edge_index, _, batch, _, _ = self.pool(x, edge_index, batch=batch)
        return self.head(self.readout(x, batch))                   # logits

    @torch.no_grad()
    def predict_proba(self, x_idx, edge_index, batch):
        return F.softmax(self.forward(x_idx, edge_index, batch), dim=1)
