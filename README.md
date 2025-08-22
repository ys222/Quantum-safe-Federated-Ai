# Quantum-Safe Federated AI — Networked Demo

This repository contains a runnable prototype of the **Quantum-Safe Federated AI** project:
- FastAPI server (`server_fastapi.py`) that accepts encrypted client updates and aggregates them.
- Client script (`client_fastapi.py`) that trains locally on synthetic data, encrypts updates (PQC sim / pyOQS), and posts to the server.
- `pqc_real.py` wrapper to use real pyOQS/liboqs if installed, otherwise falls back to simulated PQC.
- Classical PyTorch model (`model.py`) and utilities (`utils.py`).
- Optional PennyLane quantum layer in `quantum_layer.py` (used only if PennyLane is installed).
- Dockerfile and docker-compose for containerized demo.

## Quick start (local, no Docker)
1. Create a Python venv and activate it

```bash
python -m venv venv
source venv/bin/activate   # Linux/macOS
venv\Scripts\activate    # Windows
```

2. Install requirements
```bash
pip install -r requirements.txt
```

3. Start server
```bash
python server_fastapi.py
```

4. In two other terminals run clients (each simulates a client):
```bash
python client_fastapi.py --id 1 --rounds 3
python client_fastapi.py --id 2 --rounds 3
```

5. Watch server logs; after clients submit updates, you can call:
```bash
curl http://127.0.0.1:8000/aggregate
curl http://127.0.0.1:8000/global_model  # downloads base64 model
```

## Notes
- `pqc_real.py` will attempt to import `oqs` (pyOQS). If not present, it uses a safe simulation. Replace with real PQC for production.
- Use TLS and authentication for any real deployment.
