# Optional PennyLane quantum layer. This file will work only if PennyLane is installed.
try:
    import pennylane as qml
    import torch, torch.nn as nn
    dev = qml.device('default.qubit', wires=4)
    @qml.qnode(dev, interface='torch')
    def qnode(inputs, weights):
        for i in range(4):
            qml.RY(inputs[i], wires=i)
        qml.StronglyEntanglingLayers(weights, wires=range(4))
        return [qml.expval(qml.PauliZ(i)) for i in range(4)]

    class QuantumLayer(nn.Module):
        def __init__(self, in_features=16, out_features=16):
            super().__init__()
            self.in_features = in_features
            self.out_features = out_features
            self.weights = nn.Parameter(0.01 * torch.randn(2,4,3))
            self.fc = nn.Linear(4, out_features)
        def forward(self, x):
            # reduce to 4 features
            xq = x[:, :4]
            out = []
            for row in xq:
                res = qnode(row.tolist(), self.weights)
                out.append(torch.tensor(res))
            out = torch.stack(out).float()
            return torch.relu(self.fc(out))
except Exception:
    # fallback minimal pass-through layer
    import torch, torch.nn as nn
    class QuantumLayer(nn.Module):
        def __init__(self, in_features=16, out_features=16):
            super().__init__()
            self.fc = nn.Linear(in_features, out_features)
        def forward(self, x):
            return torch.relu(self.fc(x))
