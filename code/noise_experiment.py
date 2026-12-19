"""Phase 2 noise experiment: how much noise can toy LWE take before decryption breaks?

Settings used in the journal:
  KEYS = 1,   BITS = 1000    first run (one key pair per noise level)
  KEYS = 1,   BITS = 10000   rerun with more bits
  KEYS = 100, BITS = 200     averaged over many key pairs (smooth curves)
"""
import numpy as np
import matplotlib.pyplot as plt

from toy_lwe import keygen, encrypt, decrypt, rng

KEYS = 100          # key pairs per noise level
BITS = 200          # bits encrypted with each key pair
NOISE_LEVELS = [1, 10, 50, 100, 150, 200, 300, 500, 1000, 1664]


def success_rate(noise, m):
    correct = 0
    for _ in range(KEYS):
        public_key, s, e = keygen(m=m, noise=noise)
        for _ in range(BITS):
            bit = rng.integers(0, 2)
            if decrypt(s, encrypt(public_key, bit)) == bit:
                correct += 1
    return correct / (KEYS * BITS) * 100


if __name__ == "__main__":
    for m, label in [(32, "32 rows (m = 32)"), (128, "128 rows (m = 128)")]:
        rates = []
        for noise in NOISE_LEVELS:
            rates.append(success_rate(noise, m))
            print(f"m={m:<4} noise ±{noise}: {rates[-1]:.1f}% correct")
        plt.plot(NOISE_LEVELS, rates, marker="o", label=label)

    plt.axhline(50, linestyle="--", color="gray", label="50% = guessing")
    plt.xlabel("Noise size per equation (±)")
    plt.ylabel("Decryption success (%)")
    plt.title("Toy LWE: more noise vs. correct decryption")
    plt.legend()
    plt.grid(True)
    plt.savefig("noise_experiment.png", dpi=200)
    plt.show()
