import torch, torch.nn as nn, torch.nn.functional as F
try:
    from quantum_layer import QuantumLayer
    QUANTUM_AVAILABLE = True
except Exception:
    QUANTUM_AVAILABLE = False

class SimpleNN(nn.Module):
    def __init__(self, input_size=10, hidden=16, output=2, use_quantum=False):
        super().__init__()
        self.fc1 = nn.Linear(input_size, hidden)
        self.use_quantum = use_quantum and QUANTUM_AVAILABLE
        if self.use_quantum:
            self.ql = QuantumLayer(in_features=hidden, out_features=hidden)
        self.fc2 = nn.Linear(hidden, output)
    def forward(self, x):
        x = torch.relu(self.fc1(x))
        if self.use_quantum:
            x = self.ql(x)
        x = self.fc2(x)
        return x

def weights_to_bytes(model):
    import io, torch
    buffer = io.BytesIO()
    torch.save(model.state_dict(), buffer)
    return buffer.getvalue()

def bytes_to_weights(model, bts):
    import io, torch
    buffer = io.BytesIO(bts)
    state = torch.load(buffer)
    model.load_state_dict(state)
    return model
