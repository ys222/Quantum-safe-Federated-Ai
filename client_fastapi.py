import argparse, base64, os, requests, time
from model import SimpleNN, weights_to_bytes, bytes_to_weights
from utils import make_synthetic_data, get_dataloader
import torch, torch.nn as nn, torch.optim as optim
import pqc_real as pqc

SERVER = 'http://127.0.0.1:8000'

def local_train_and_send(client_id, rounds=3, epochs=1, lr=0.05, datapoints=200):
    # download global model
    r = requests.get(f"{SERVER}/global_model")
    model_b64 = r.json().get('model_b64')
    model = SimpleNN(input_size=10, hidden=16, output=2)
    if model_b64:
        try:
            b = base64.b64decode(model_b64)
            model = bytes_to_weights(model, b)
        except Exception:
            pass
    X, y = make_synthetic_data(n=datapoints, input_dim=10, seed=client_id)
    loader = get_dataloader(X, y, batch_size=32)
    loss_fn = nn.CrossEntropyLoss()
    opt = optim.SGD(model.parameters(), lr=lr)
    model.train()
    for e in range(epochs):
        for xb, yb in loader:
            opt.zero_grad()
            out = model(xb)
            loss = loss_fn(out, yb)
            loss.backward()
            opt.step()
    # PQC keygen (persist keys locally)
    pk_file = f'client{client_id}_pk.txt'
    sk_file = f'client{client_id}_sk.txt'
    if not os.path.exists(pk_file):
        pk, sk = pqc.keygen()
        open(pk_file,'w').write(pk)
        open(sk_file,'w').write(sk)
    else:
        pk = open(pk_file).read()
        sk = open(sk_file).read()
    ct, ss = pqc.encapsulate(pk)
    wb = weights_to_bytes(model)
    cipher = pqc.encrypt_weights(wb, ss)
    payload = {
        'client_id': client_id,
        'round': 0,
        'ct': ct,
        'cipher_b64': base64.b64encode(cipher).decode(),
        'pk': pk
    }
    resp = requests.post(f"{SERVER}/submit_update", data=payload)
    print('Client', client_id, 'sent update response:', resp.json())

if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--id', type=int, required=True)
    parser.add_argument('--rounds', type=int, default=3)
    args = parser.parse_args()
    for r in range(args.rounds):
        local_train_and_send(args.id, rounds=args.rounds, epochs=1)
        time.sleep(1)
