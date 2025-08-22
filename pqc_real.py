# pqc_real.py - try to use pyOQS/liboqs if available, else fallback to a lightweight simulation.
try:
    import oqs
    import base64
    def keygen():
        kem = oqs.KeyEncapsulation('Kyber512')
        pk = kem.generate_keypair()
        sk = kem.export_secret()
        return base64.b64encode(pk).decode(), base64.b64encode(sk).decode()
    def encapsulate(pk_b64):
        kem = oqs.KeyEncapsulation('Kyber512')
        pk = base64.b64decode(pk_b64.encode())
        ct, ss = kem.encapsulate(pk)
        return base64.b64encode(ct).decode(), base64.b64encode(ss).decode()
    def decapsulate(ct_b64, pk_b64):
        kem = oqs.KeyEncapsulation('Kyber512')
        ct = base64.b64decode(ct_b64.encode())
        pk = base64.b64decode(pk_b64.encode())
        # Note: actual decapsulation normally uses secret key, this wrapper is illustrative
        ss = kem.decapsulate(ct)
        return base64.b64encode(ss).decode()
    def encrypt_weights(wbytes, ss_b64):
        # symmetric XOR like simulation
        import hashlib
        key = hashlib.sha256(ss_b64.encode()).digest()
        out = bytearray()
        for i,b in enumerate(wbytes):
            out.append(b ^ key[i % len(key)])
        return bytes(out)
    def decrypt_weights(cbytes, ss_b64):
        return encrypt_weights(cbytes, ss_b64)
except Exception:
    # fallback simulation
    import hashlib, os, base64
    def keygen(seed=None):
        if seed is None:
            seed = os.urandom(32)
        pk = hashlib.sha256(b'pk'+seed).hexdigest()
        sk = hashlib.sha256(b'sk'+seed).hexdigest()
        return pk, sk
    def encapsulate(pk):
        nonce = os.urandom(16)
        ct = hashlib.sha256(pk.encode()+nonce).hexdigest()
        ss = hashlib.sha256(ct.encode()+pk.encode()).hexdigest()
        return ct, ss
    def decapsulate(ct, pk):
        ss = hashlib.sha256(ct.encode()+pk.encode()).hexdigest()
        return ss
    def encrypt_weights(wbytes, ss_hex):
        key = hashlib.sha256(ss_hex.encode()).digest()
        out = bytearray()
        for i,b in enumerate(wbytes):
            out.append(b ^ key[i % len(key)])
        return bytes(out)
    def decrypt_weights(cbytes, ss_hex):
        return encrypt_weights(cbytes, ss_hex)
