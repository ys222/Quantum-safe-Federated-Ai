import numpy as np
import torch

def make_synthetic_data(n=200, input_dim=10, seed=0):
    rng = np.random.RandomState(seed)
    X = rng.randn(n, input_dim).astype(np.float32)
    w = rng.randn(input_dim)
    logits = X.dot(w)
    y = (logits > 0).astype(np.int64)
    return X, y

def get_dataloader(X, y, batch_size=32):
    X_t = torch.tensor(X)
    y_t = torch.tensor(y)
    ds = torch.utils.data.TensorDataset(X_t, y_t)
    return torch.utils.data.DataLoader(ds, batch_size=batch_size, shuffle=True)

def average_state_dicts(state_dicts):
    import copy
    avg = copy.deepcopy(state_dicts[0])
    for k in avg:
        for sd in state_dicts[1:]:
            avg[k] = avg[k] + sd[k]
        avg[k] = avg[k] / len(state_dicts)
    return avg
