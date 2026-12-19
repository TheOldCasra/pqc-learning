import mlx.core as mx

def keygen(n=16, m=32, q=3329, noise=1):
    s = mx.random.randint(0, q, (n,))                # secret key
    A = mx.random.randint(0, q, (m, n))              # public matrix
    e = mx.random.randint(-noise, noise + 1, (m,))   # small noise
    b = ((A * s).sum(axis=1) + e) % q                # A·s + e, without @
    return (A, b), s, e

def encrypt(public_key, bit, q=3329):
    A, b = public_key
    m = A.shape[0]
    pick = mx.random.randint(0, 2, (m,))
    u = (pick[:, None] * A).sum(axis=0) % q          # pick @ A
    v = ((pick * b).sum() + bit * (q // 2)) % q      # pick @ b
    return u, v

def decrypt(s, ciphertext, q=3329):
    u, v = ciphertext
    x = ((v - (u * s).sum()) % q).item()             # .item() gives a plain Python int
    return 1 if q // 4 < x < 3 * q // 4 else 0

public_key, s, e = keygen()
correct = 0
for _ in range(1000):
    bit = mx.random.randint(0, 2, ()).item()
    if decrypt(s, encrypt(public_key, bit)) == bit:
        correct += 1
print(f"{correct}/1000 decrypted correctly")
