"""Toy LWE encryption (Regev's scheme) in NumPy.

For learning only: never use this to protect real data.
"""
import numpy as np

rng = np.random.default_rng()


def keygen(n=16, m=32, q=3329, noise=1):
    s = rng.integers(0, q, size=n)               # secret key: n random numbers mod q
    A = rng.integers(0, q, size=(m, n))          # public matrix: m rows, n columns
    e = rng.integers(-noise, noise + 1, size=m)  # small noise, one per row
    b = (A @ s + e) % q                          # public key part: A·s + e mod q
    return (A, b), s, e


def encrypt(public_key, bit, q=3329):
    A, b = public_key
    m = A.shape[0]
    pick = rng.integers(0, 2, size=m)            # 1 = use this row, 0 = skip it
    u = (pick @ A) % q                           # sum of the picked rows of A
    v = (pick @ b + bit * (q // 2)) % q          # sum of the picked b's, + q/2 if bit is 1
    return u, v


def decrypt(s, ciphertext, q=3329):
    u, v = ciphertext
    x = (v - u @ s) % q                          # leftover = message + noise
    if q // 4 < x < 3 * q // 4:                  # middle half of the clock: near q/2
        return 1
    return 0                                     # outer quarters: near 0


if __name__ == "__main__":
    public_key, s, e = keygen()
    correct = 0
    for _ in range(1000):
        bit = rng.integers(0, 2)
        if decrypt(s, encrypt(public_key, bit)) == bit:
            correct += 1
    print(f"{correct}/1000 decrypted correctly")
