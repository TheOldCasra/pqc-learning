"""Toy LWE: NumPy vs MLX. Same scheme, same sizes, same timing method."""
import time, statistics, platform
import numpy as np
import mlx.core as mx

Q = 3329
I64 = mx.int64   # int32 overflows once n > 193: n * 3328 * 3328 passes 2,147,483,647
rng = np.random.default_rng(1)

def timeit(fn, reps):
    ts = []
    for _ in range(reps):
        t0 = time.perf_counter(); fn(); ts.append(time.perf_counter() - t0)
    return statistics.median(ts)

# ---------- NumPy ----------
def np_keygen(n, m):
    s = rng.integers(0, Q, n); A = rng.integers(0, Q, (m, n)); e = rng.integers(-1, 2, m)
    return (A, (A @ s + e) % Q), s
def np_encrypt(pk, bit):
    A, b = pk; pick = rng.integers(0, 2, A.shape[0])
    return (pick @ A) % Q, (pick @ b + bit * (Q // 2)) % Q
def np_decrypt(s, ct):
    u, v = ct; x = int((v - u @ s) % Q); return 1 if Q // 4 < x < 3 * Q // 4 else 0
def np_encrypt_batch(pk, bits):           # all bits at once
    A, b = pk; P = rng.integers(0, 2, (len(bits), A.shape[0]))
    return (P @ A) % Q, (P @ b + bits * (Q // 2)) % Q
def np_decrypt_batch(s, U, V):
    x = (V - U @ s) % Q; return ((x > Q // 4) & (x < 3 * Q // 4)).astype(int)

# ---------- MLX (integer matmul not allowed, so multiply-and-sum) ----------
def mx_keygen(n, m):
    s = mx.random.randint(0, Q, (n,), dtype=I64); A = mx.random.randint(0, Q, (m, n), dtype=I64); e = mx.random.randint(-1, 2, (m,), dtype=I64)
    b = ((A * s).sum(axis=1) + e) % Q; mx.eval(s, A, b)
    return (A, b), s
def mx_encrypt(pk, bit):
    A, b = pk; pick = mx.random.randint(0, 2, (A.shape[0],), dtype=I64)
    u = (pick[:, None] * A).sum(axis=0) % Q; v = ((pick * b).sum() + bit * (Q // 2)) % Q
    mx.eval(u, v); return u, v
def mx_decrypt(s, ct):
    u, v = ct; x = ((v - (u * s).sum()) % Q).item(); return 1 if Q // 4 < x < 3 * Q // 4 else 0
def mx_encrypt_batch(pk, bits):
    A, b = pk; P = mx.random.randint(0, 2, (bits.shape[0], A.shape[0]), dtype=I64)
    U = (P[:, :, None] * A[None]).sum(axis=1) % Q
    V = ((P * b).sum(axis=1) + bits * (Q // 2)) % Q
    mx.eval(U, V); return U, V
def mx_decrypt_batch(s, U, V):
    x = (V - (U * s).sum(axis=1)) % Q
    r = ((x > Q // 4) & (x < 3 * Q // 4)); mx.eval(r); return r

def run(n, m, nbits):
    out = {"n": n, "m": m}
    # correctness
    pk, s = np_keygen(n, m); bits = rng.integers(0, 2, nbits)
    out["np_ok"] = sum(np_decrypt(s, np_encrypt(pk, int(x))) == x for x in bits)
    mpk, ms = mx_keygen(n, m)
    out["mx_ok"] = sum(mx_decrypt(ms, mx_encrypt(mpk, int(x))) == x for x in bits)
    reps = 20 if n <= 256 else 5
    out["np_keygen"] = timeit(lambda: np_keygen(n, m), reps)
    out["mx_keygen"] = timeit(lambda: mx_keygen(n, m), reps)
    out["np_loop"] = timeit(lambda: [np_decrypt(s, np_encrypt(pk, int(x))) for x in bits], 3)
    out["mx_loop"] = timeit(lambda: [mx_decrypt(ms, mx_encrypt(mpk, int(x))) for x in bits], 3)
    if n > 256:      # the MLX batch builds a bits x m x n array: about 8 GB at n=1024
        return out
    mbits = mx.array(bits)
    out["np_batch"] = timeit(lambda: np_decrypt_batch(s, *np_encrypt_batch(pk, bits)), reps)
    out["mx_batch"] = timeit(lambda: mx_decrypt_batch(ms, *mx_encrypt_batch(mpk, mbits)), reps)
    return out

if __name__ == "__main__":
    print("Machine:", platform.platform())
    print("numpy", np.__version__, "| mlx", mx.__version__ if hasattr(mx, "__version__") else "?", "| device", mx.default_device())

    # The float32 trap: the reason MLX can't just use @ with floats here.
    A = rng.integers(0, Q, (32, 16)); s = rng.integers(0, Q, 16)
    exact = A @ s
    f32 = np.array(mx.array(A.astype(np.float32)) @ mx.array(s.astype(np.float32))).astype(np.int64)
    bad = int((exact != f32).sum())
    print(f"float32 trap: {bad}/32 sums of A·s came out wrong (largest exact sum {exact.max():,}, float32 is exact only up to 16,777,216)")
    print(f"  mod-q results that differ: {int(((exact % Q) != (f32 % Q)).sum())}/32")

    for n, m in [(16, 32), (256, 512), (1024, 2048)]:
        r = run(n, m, 1000)
        print(f"\nn={n}, m={m}  correct: numpy {r['np_ok']}/1000, mlx {r['mx_ok']}/1000")
        for k, lab in [("keygen", "keygen"), ("loop", "1000 bits one by one"), ("batch", "1000 bits in one batch")]:
            if "np_" + k not in r: continue
            a, b = r["np_" + k] * 1000, r["mx_" + k] * 1000
            print(f"  {lab:24s} numpy {a:9.2f} ms   mlx {b:9.2f} ms   mlx/numpy {b/a:6.2f}x")
