# Post-quantum crypto learning journal

Started December 13, 2026

## Challenge statement: Build It, Break It, Benchmark It

**Mission:** understand post-quantum cryptography from the inside out. Build a toy version of the math behind ML-KEM, break it to see why it works, then measure how the real algorithms compare with the classical crypto used across the internet today.

**Ground rules**

- AI may write the code, but I must be able to explain every line in my own words. If I can't, I ask the AI to explain it until I can.
- Keep a short learning log: after each phase, 3 to 5 sentences on what I learned and what surprised me. This becomes the backbone of the final write-up.
- Toy code is for learning only and is never used to protect real data.

**Suggested timeline:** about 4 weeks, one phase per few evenings.

### Phase 1: Clock math (warm-up)

**Goal:** be comfortable with arithmetic mod q.

**Tasks:** learn addition, subtraction, multiplication and modular inverses mod a prime. Practice with q = 3329, the actual modulus used in ML-KEM.

**Passed when:** without code, I can compute (2000 + 1500) mod 3329 and (−5) mod 3329, and explain what a modular inverse is and why it always exists when q is prime.

### Phase 2: Build toy LWE

**Goal:** encrypt and decrypt a single bit using Learning With Errors.

**Tasks:**

1. Using NumPy, implement key generation, encryption of one bit, and decryption.
2. Starting parameters: dimension n = 16, number of samples m = 32, modulus q = 3329, noise chosen randomly from {−1, 0, 1}.
3. Encrypt and decrypt 1,000 random bits and record the success rate.
4. Noise experiment: gradually widen the noise range (±1, ±5, ±20, ±50, …), record the decryption success rate at each level, and plot noise size against success rate.

**Passed when:** decryption works 100% of the time at low noise, I have a chart showing where it starts failing, and I can explain why it fails: the total noise grew past about q/4, so the decryptor can no longer tell "near 0" from "near q/2".

### Phase 3: Break my own scheme

**Goal:** prove to myself that the noise is what provides security.

**Tasks:**

1. Set the noise to zero. Using only the public key, recover the secret vector **s** with Gaussian elimination mod q.
2. Turn the noise back on (±1) and run the same attack. Observe what happens.

**Passed when:** the attack recovers **s** exactly without noise, fails with noise, and I can explain in two sentences why tiny errors ruin Gaussian elimination.

### Phase 4: Benchmark the real thing

**Goal:** measure real post-quantum algorithms against classical ones.

**Tasks:**

1. Install `liboqs-python`, plus Python's `cryptography` library for the classical algorithms.
2. Compare these groups:
   - Key exchange: ML-KEM-512, ML-KEM-768, ML-KEM-1024 vs. X25519, ECDH P-256, and RSA-2048 / RSA-3072
   - Signatures: ML-DSA-44, ML-DSA-65, ML-DSA-87 vs. Ed25519, ECDSA P-256, and RSA-2048 / RSA-3072
3. Measure sizes (public key, private key, ciphertext or signature) and speed (key generation, encapsulate/decapsulate, sign/verify).
4. Run each operation at least 1,000 times and report the median, not a single run.
5. Present the results in one table per group and at least two charts.

**Passed when:** I can answer from my own data: "Is post-quantum crypto slower, bigger, or both?" and "Which classical algorithm is the most expensive to replace, and why?"

### Phase 5: Catch it in the wild

**Goal:** see post-quantum crypto protecting real internet traffic.

**Tasks:**

1. Open Wireshark, start a capture, and visit a site that supports post-quantum TLS (Cloudflare-hosted sites are a reliable choice) in an up-to-date Chrome or Firefox.
2. Filter for `tls.handshake.type == 1` and inspect the ClientHello.
3. Find the `key_share` extension and identify the hybrid group (look for X25519MLKEM768).

**Passed when:** I have a screenshot showing the hybrid key share and can explain why it's about 1,200 bytes when an X25519 share alone is 32, linking it back to my Phase 4 measurements.

### Final deliverable

A blog post or report titled something like "I Built, Broke, and Benchmarked Post-Quantum Crypto", containing:

- A plain-language explanation of LWE using my Phase 2 code
- My noise-vs-success chart and what it shows
- The Phase 3 attack and why noise defeats it
- Benchmark tables and charts, with my conclusions
- The Wireshark screenshot connecting it all to real-world traffic
- Code on GitHub with a clear README

### Bonus challenges (optional)

- Bigger n: in Phase 3, try the noisy attack at n = 4, 8, 16 and see whether brute force is still possible at small sizes.
- Hybrid key exchange: combine X25519 and ML-KEM-768 secrets myself (hash them together), mimicking what browsers do.
- Network cost: estimate how many extra bytes a full TLS handshake would need if signatures also switched to ML-DSA.

## Background: why post-quantum cryptography

Today's public-key crypto (RSA and elliptic curves) can be broken by a large enough quantum computer, so the world is switching to new algorithms that quantum computers can't break.

### The problem

RSA and elliptic-curve crypto rely on math problems that are extremely hard for normal computers, such as factoring huge numbers. Shor's algorithm, running on a big quantum computer, solves those problems quickly and breaks the locks. That machine doesn't exist yet, but attackers can record encrypted traffic now and decrypt it later once one does ("harvest now, decrypt later").

Symmetric crypto is in much better shape. Grover's algorithm only speeds up brute force, so AES-256 is considered quantum resistant and doesn't need replacing.

### Where things stand (as of December 2026)

- NIST published the first three standards on August 13, 2024: FIPS 203 (ML-KEM, from Kyber), FIPS 204 (ML-DSA, from Dilithium) and FIPS 205 (SLH-DSA, from SPHINCS+). [NIST](https://csrc.nist.gov/projects/post-quantum-cryptography/post-quantum-cryptography-standardization)
- FALCON will become FIPS 206 (FN-DSA), a signature scheme with smaller signatures; it is still in development.
- HQC was selected on March 11, 2025 as a backup key exchange. It is built on error-correcting codes instead of lattices, so there is a fallback if lattice crypto is ever broken.
- In May 2026, NIST advanced 9 more signature algorithms to a third round of evaluation. [NIST](https://csrc.nist.gov/Projects/post-quantum-cryptography/post-quantum-cryptography-standardization/additional-digital-signature-schemes)
- NIST's final transition plan (October 27, 2026) deprecates quantum-vulnerable public-key crypto after 2030 and disallows it after 2035. [PostQuantum.com](https://postquantum.com/security-pqc/nist-ir-8547-final/)

### Core concepts

- **KEM vs. signature.** A KEM (key encapsulation mechanism) is how two computers agree on a shared secret key over the internet, replacing Diffie-Hellman. A signature proves who sent something and that it wasn't changed. They use different algorithms.
- **Lattice math (Learning With Errors).** The heart of ML-KEM and ML-DSA. Solving a system of linear equations is easy, but adding small random noise to every equation makes recovering the secret extremely hard, even for a quantum computer.
- **Hybrid cryptography.** Systems currently combine a classical algorithm with a post-quantum one (for example X25519 + ML-KEM), so they stay safe even if the newer algorithm has a flaw.
- **Crypto-agility.** Designing systems so algorithms can be swapped without rebuilding everything, since more changes are coming.

### The tool for Phase 4: liboqs

The Open Quantum Safe project packages the post-quantum algorithms in **liboqs**, a free library written in C. The `liboqs-python` package is a thin wrapper so I can call it from Python. It does three things: generate keys, encapsulate a shared secret, and sign messages.

The trade-off I expect to measure: post-quantum keys are much bigger (an X25519 public key is 32 bytes, an ML-KEM-768 public key is 1,184 bytes; an Ed25519 signature is 64 bytes, an ML-DSA-65 signature is about 3,300), but ML-KEM is very fast, often faster than RSA.

## Phase 1: Modular arithmetic (passed)

Modular arithmetic is clock math: numbers wrap around after reaching q, so every value lives between 0 and q − 1.

### Wrapping around

With q = 3329, picture a clock with 3329 positions (0 to 3328).

- **Going past the top:** (2000 + 1500) mod 3329 = 3500 − 3329 = **171**.
- **Going below zero:** (−5) mod 3329 means starting at 0 and moving 5 steps backwards, which wraps to the top: 3329 − 5 = **3324**. Check: 3324 + 5 = 3329, which is 0 mod 3329, so 3324 behaves exactly like −5.

This matters for LWE because negative noise like −1 is stored as 3328.

### Modular inverse

The inverse of a number a is the number b such that a × b ≡ 1 (mod q). It plays the role of "1/a": since clock math has no fractions, dividing by a means multiplying by its inverse.

Example mod 7: the inverse of 3 is 5, because 3 × 5 = 15 and 15 mod 7 = 1. So in mod-7 world, "1/3" is 5.

### Why q must be prime

Try to find the inverse of 2 mod 6 by multiplying 2 by every possible number: 2×0 = 0, 2×1 = 2, 2×2 = 4, 2×3 = 6 → 0, 2×4 = 8 → 2, 2×5 = 10 → 4. The result is only ever 0, 2 or 4, never 1. Because 2 and 6 share the factor 2, every multiple of 2 stays even, so 2 has no inverse mod 6.

The rule: **a has an inverse mod q only if a and q share no common factor.** A prime q has no factors except 1 and itself, so every nonzero number has an inverse. This is needed in Phase 3, because Gaussian elimination divides by pivot values constantly. q = 3329 is prime, so every division works.

In Python, `x % q` handles negatives correctly, and `pow(a, -1, q)` computes an inverse.

### My practice answers

| Question | My answer | Correct answer | Note |
| --- | --- | --- | --- |
| (2000 + 1500) mod 3329 | 171 | 171 | Correct |
| (−5) mod 3329 | 1 | 3324 | Moving backwards wraps to 3329 − 5 |
| (3000 × 2) mod 3329 | 2671 | 2671 | Correct: 6000 − 3329 |
| (−100) mod 3329 | 3229 | 3229 | Correct: 3329 − 100 |
| Inverse of 2 mod 3329 | 1664 | 1665 | 2 × 1664 = 3328 ≡ −1; 2 × 1665 = 3330 ≡ 1. Always verify by multiplying back |
| Does 4 have an inverse mod 10? | No | No | Correct: 4 and 10 share the factor 2 |

My wrong answer 1664 turned out to be useful: it is roughly q/2, the exact value LWE uses to encode a 1 bit.

### Learning log

Modular arithmetic wraps numbers around a clock of size q, so negative numbers become large positive ones (−5 becomes 3324). An inverse is the mod-q version of a fraction: the number that multiplies to 1. Inverses only exist when the number shares no factor with q, which is why a prime q guarantees every nonzero number can be divided by.

## Phase 2: How LWE works, by hand

LWE hides a secret inside linear equations by adding a little noise to each one; the noise makes the secret impossible to recover, but small enough that the key owner can still decrypt.

### The core idea

Suppose everything is mod 17 and the secret is **s** = (3, 5).

- **Without noise:** (2, 7) · **s** = 2×3 + 7×5 = 41 → 41 mod 17 = **7**. With two or three such equations, Gaussian elimination recovers **s**, exactly as in a linear algebra course.
- **With noise:** add a small random error, say +1, and publish **8** instead of 7. Gaussian elimination now fails: each elimination step adds and multiplies the small errors until they are huge and the answer is garbage. With hundreds of dimensions, nobody knows how to recover **s** efficiently, not even with a quantum computer.

### The big picture: three steps

1. **Alice makes keys (keygen).** She keeps a secret **s** and publishes a matrix **A** and a vector **b = A·s + e**, where **e** is small noise.
2. **Bob locks a bit (encrypt).** Using only the public key, he picks a random subset of rows, adds those rows of A to get **u**, adds the matching entries of b to get **v**, and adds about q/2 to v if the bit is 1.
3. **Alice unlocks it (decrypt).** She computes **v − u·s**. If the result is near 0, the bit is 0; if it is near q/2, the bit is 1.

### Worked example: encrypting the bit 1

Setup: q = 17 (so "half of q" is about 8), secret **s** = (3, 5), noise **e** = (+1, −1, +1).

| Row of A | Calculation of b = A·s + e | b mod 17 |
| --- | --- | --- |
| (2, 7) | 2×3 + 7×5 + 1 = 42 | 8 |
| (4, 1) | 4×3 + 1×5 − 1 = 16 | 16 |
| (6, 3) | 6×3 + 3×5 + 1 = 34 | 0 |

The public key is **A** and **b** = (8, 16, 0). Without knowing **s** and **e**, b looks random.

**Encrypt the bit 1, picking rows 1 and 3:**

- **u** = row 1 + row 3 = (2+6, 7+3) = (8, 10)
- **v** = b₁ + b₃ + 8 = 8 + 0 + 8 = 16
- Ciphertext: ((8, 10), 16)

**Decrypt with the secret key:**

- u·s = 8×3 + 10×5 = 74 → 74 mod 17 = 6
- v − u·s = 16 − 6 = 10
- 10 is 2 away from 8 and 7 away from 0 (or 17), so the bit is **1**.

### Why the answer is close, not exact

When Alice subtracts, the row·s parts cancel completely and only the message plus the noise of the picked rows is left:

```latex
v - u \cdot s = (\text{row}_1 \cdot s + e_1) + (\text{row}_3 \cdot s + e_3) + 8 - (\text{row}_1 \cdot s + \text{row}_3 \cdot s) = e_1 + e_3 + 8
```

In the example that is 1 + 1 + 8 = 10. The secret disappears, but the noise stays.

### When it breaks

If the picked rows added up to +5 noise while encrypting a 0, decryption would give 5. That is 3 away from 8 and 5 away from 0, so it would wrongly decode as 1.

The rule: **the total noise must stay below about q/4** (about 4 for q = 17, about 832 for q = 3329). More noise makes the scheme harder to attack; too much noise breaks decryption. That is the trade-off the noise experiment measures.

### My practice: encrypting the bit 0 by hand

![Encrypting the bit 0 by hand](paper/phase2_encrypt_bit0_by_hand.jpg)

Same A, b and s; I picked rows 1 and 2.

| Step | My work | Check |
| --- | --- | --- |
| Public key b | (8, 16, 0) | Correct |
| u = row 1 + row 2 | (2+4, 7+1) = (6, 8) | Correct |
| v = b₁ + b₂ | 24 | Must reduce: 24 mod 17 = **7** |
| Ciphertext | ((6, 8), 24) | Should be ((6, 8), 7) |
| u·s | 6×3 + 8×5 = 58 → mod 17 = 7 | Correct |
| v − u·s | 24 − 7 = 17 | Must reduce: 17 mod 17 = **0** |
| Decision | (missing) | 0 is near 0, so the bit is **0** |

The result came out exactly 0 because the noise of the picked rows was e₁ + e₂ = (+1) + (−1) = 0: the two errors canceled. Using all three rows would leave a leftover of 1 (1 − 1 + 1), which still decodes to 0.

**Habit to keep:** reduce mod q after every step, and always finish with "closer to 0 or closer to q/2, so the bit is ?". A forgotten `% q` is the most common bug in the code, and causes exactly this kind of result (17 instead of 0).

## Phase 2: Toy LWE in Python

The code does exactly what I did on paper, with bigger numbers: 16 secret values instead of 2, 32 rows instead of 3, and q = 3329 instead of 17. With noise ±1, all 1,000 test bits should decrypt correctly.

### Setup

- Check Python and pip: `python --version` and `python -m pip --version` (or `python3` on Mac and Linux).
- If pip is missing: `python -m ensurepip --upgrade` (on Ubuntu/Debian: `sudo apt install python3-pip`). If Python is missing, install it from python.org and tick "Add Python to PATH" on Windows.
- Install NumPy: `python -m pip install numpy`.
- Easiest option: **Google Colab** (colab.research.google.com) runs Python in the browser with NumPy already installed. It works for Phases 2 and 3; a local setup matters more for Phase 4.

### Step 1: Key generation (Alice)

```python
import numpy as np

rng = np.random.default_rng()

def keygen(n=16, m=32, q=3329, noise=1):
    s = rng.integers(0, q, size=n)               # secret key: n random numbers mod q
    A = rng.integers(0, q, size=(m, n))          # public matrix: m rows, n columns
    e = rng.integers(-noise, noise + 1, size=m)  # small noise, one per row
    b = (A @ s + e) % q                          # public key part: A·s + e mod q
    return (A, b), s, e
```

How it maps to the paper version:

- `s` is the (3, 5) from paper, but 16 random numbers.
- `A` is the 3×2 matrix, but 32×16.
- `e` is the (+1, −1, +1), one noise value per row.
- `A @ s` is matrix-times-vector multiplication. `@` is NumPy's symbol for it, and it computes every row·s at once, like b₁, b₂, b₃.
- `% q` reduces everything into 0 to q − 1.
- The function returns `e` only to inspect it while learning. A real scheme throws the noise away.

**Test against the paper:**

```python
A = np.array([[2, 7], [4, 1], [6, 3]])
s = np.array([3, 5])
e = np.array([1, -1, 1])
print((A @ s + e) % 17)   # prints [ 8 16  0]
```

**Questions about Step 1**

| Question | Answer |
| --- | --- |
| Why `noise + 1` in the line that creates `e`? | `rng.integers(low, high)` never includes `high`. `rng.integers(-1, 1)` only gives −1 or 0; `rng.integers(-1, 2)` gives −1, 0 or 1. The same rule applies to `range(5)`, which gives 0 to 4. |
| Which variables are public, and which are secret? | A and b are public (the public key). s is the secret key, and e must stay hidden too: knowing e gives A·s = b − e, which Gaussian elimination solves. (My answer was correct.) |
| What does −1 become after `% q`? | 3328: one step backwards from 0 on the clock. Decryption still treats it as 1 away from 0, because of the wraparound. |

### Step 2: Encryption (Bob), my version

```python
def encrypt(public_key, bit, q=3329):
    A, b = public_key
    m = A.shape[0]                          # number of rows
    pick = rng.integers(0, 2, size=m)       # 1 = use this row, 0 = skip it
    u = (pick @ A) % q                      # sum of the picked rows of A, mod q
    v = (pick @ b + bit * (q // 2)) % q     # sum of the picked b's, +1664 if bit is 1, mod q
    return u, v
```

Why it works:

- `pick @ A` adds up exactly the picked rows: on paper, pick = \[1, 1, 0\] gave (2+4, 7+1) = (6, 8).
- `pick @ b` is a dot product that adds only the picked entries of b: on paper, 8 + 16 = 24.
- `bit * (q // 2)` avoids an `if`: it adds nothing when the bit is 0 and 1664 when it is 1. `//` is whole-number division, so 3329 // 2 = 1664.
- `% q` on both keeps v at 7 instead of 24, the fix from the paper practice.

**Test against the paper:**

```python
A = np.array([[2, 7], [4, 1], [6, 3]])
b = np.array([8, 16, 0])
pick = np.array([1, 1, 0])
q = 17
print((pick @ A) % q)                 # [6 8]
print((pick @ b + 0 * (q // 2)) % q)  # 7
```

### Step 3: Decryption (Alice)

My first attempt computed the leftover correctly but returned the ciphertext and x instead of a bit:

```python
def decrypt(s, ciphertext, q=3329):
    u, v = ciphertext
    x = (v - u @ s) % q
    return ciphertext, x
```

The missing piece is the decision: is x closer to 0 or to q/2? Because of wraparound, a value like 3327 is really −2, which is near 0.

| x value | What it really is | Decision |
| --- | --- | --- |
| 2 | 0 + small noise | bit 0 |
| 3327 | 0 − 2 (wrapped around) | bit 0 |
| 1666 | 1664 + 2 | bit 1 |
| 1661 | 1664 − 3 | bit 1 |

Split the clock into four quarters using q // 4 = 832: from 0 to 832 is near 0, from 832 to 2496 (the middle half) is near 1664, and from 2496 to 3328 is near 3329, which is 0 wrapped around. So the decision is one question: is x in the middle half?

```python
def decrypt(s, ciphertext, q=3329):
    u, v = ciphertext
    x = (v - u @ s) % q                     # leftover = message + noise
    if q // 4 < x < 3 * q // 4:             # middle half: near q/2
        return 1
    else:                                   # outer quarters: near 0
        return 0
```

Check with the paper examples (q = 17, middle half roughly 4 to 12): the bit-0 example gave x = 0, so bit 0; the bit-1 example gave x = 10, so bit 1.

### The complete program

```python
import numpy as np

rng = np.random.default_rng()

def keygen(n=16, m=32, q=3329, noise=1):
    s = rng.integers(0, q, size=n)
    A = rng.integers(0, q, size=(m, n))
    e = rng.integers(-noise, noise + 1, size=m)
    b = (A @ s + e) % q
    return (A, b), s, e

def encrypt(public_key, bit, q=3329):
    A, b = public_key
    m = A.shape[0]
    pick = rng.integers(0, 2, size=m)
    u = (pick @ A) % q
    v = (pick @ b + bit * (q // 2)) % q
    return u, v

def decrypt(s, ciphertext, q=3329):
    u, v = ciphertext
    x = (v - u @ s) % q
    if q // 4 < x < 3 * q // 4:
        return 1
    else:
        return 0

# Test: Alice makes keys, Bob sends 1000 random bits, Alice decrypts them
public_key, s, e = keygen()
correct = 0
for _ in range(1000):
    bit = rng.integers(0, 2)
    ciphertext = encrypt(public_key, bit)
    if decrypt(s, ciphertext) == bit:
        correct += 1
print(f"{correct}/1000 decrypted correctly")
```

Expected output: `1000/1000 decrypted correctly`.

## Phase 2: Noise experiment

The last part of Phase 2 makes the noise bigger and bigger to find where decryption starts failing, which shows the core trade-off of LWE.

### What to expect

Decryption breaks when the leftover noise pushes x past the quarter mark, 832 for q = 3329. Bob picks about half of the 32 rows, so roughly 16 noise values get added together.

**My predictions (to fill in before running):**

My guess before running: decryption fails once all the noises add up in the same direction and push x past q/4. As a formula: if m × noise > q/4, decryption can fail.

**Refined:** that formula is a guarantee, not the point where failures start. While m × noise < q/4 = 832, failure is impossible: up to ±26 for m = 32 and ±6 for m = 128. But Bob picks only about half the rows, and random noises mostly cancel, because a sum of random values grows with the square root of how many are added. So failures should start far later than ±26, and 128 rows should break at about 2x lower noise than 32 rows, not 4x.

### Experiment code

This goes in a new Colab cell below the complete program. Only the outer loop is new: it reruns the 1,000-bit test for each noise level and stores the result, then `matplotlib` draws the chart. `keygen`, `encrypt` and `decrypt` don't change.

```python
import matplotlib.pyplot as plt

noise_levels = [1, 10, 50, 100, 150, 200, 300, 500, 1000, 1664]
success_rates = []

for noise in noise_levels:
    public_key, s, e = keygen(noise=noise)     # new keys with this noise level
    correct = 0
    for _ in range(1000):
        bit = rng.integers(0, 2)
        if decrypt(s, encrypt(public_key, bit)) == bit:
            correct += 1
    success_rates.append(correct / 1000 * 100)
    print(f"noise ±{noise}: {correct/10:.1f}% correct")

plt.plot(noise_levels, success_rates, marker="o")
plt.xlabel("Noise size (±)")
plt.ylabel("Decryption success (%)")
plt.title("Toy LWE: more noise vs. correct decryption")
plt.grid(True)
plt.show()
```

### Results

One key pair per noise level, 1,000 bits each, run on my Mac with `noise_experiment.py`, which adds a second curve where Bob picks from 128 rows.

| Noise | 32 rows | 128 rows |
| --- | --- | --- |
| ±1 to ±50 | 100% | 100% |
| ±100 | 100% | 98.0% |
| ±150 | 95.2% | 25.9% |
| ±200 | 99.4% | 76.9% |
| ±300 | 50.0% | 49.3% |
| ±500 | 64.1% | 48.0% |
| ±1000 | 51.2% | 48.5% |
| ±1664 | 48.2% | 48.0% |

![Noise experiment, 1,000 bits per level](../figures/noise_experiment_1000bits.png)

### What the results show

- **The guarantee held, and was far too cautious.** No failures until ±150 with 32 rows, well past the guaranteed-safe ±26.
- **More rows break sooner.** With 128 rows the first failures came at ±100.
- **Huge noise ends at guessing.** Both curves settle near 50%: x lands anywhere on the clock, so Alice is right about half the time.
- **The surprise: 25.9%, worse than guessing.** The noise e is fixed when the keys are made, so one key pair can be unlucky. In a check of 300 key pairs at 128 rows and ±150, keys that decrypted below 50% had all their noise adding up to about 2,160 in one direction; keys above 80% had about 290. Bob’s picked rows carry about half of it, roughly 1,080, past the 832 line, so most bits flip. The same effect explains the bumps, like ±150 doing worse than ±200 with 32 rows.
- **2x or 4x?** Averaged over 100 key pairs, 32 rows at ±200 and 128 rows at ±100 both decrypt 92% of bits: exactly 2x, the square-root effect.

### Rerun with 10,000 bits

More bits smoothed the 32-row curve at low noise but left the 128-row dips in place: they come from the key, not the bits.

My prediction: nothing changes except that the curve gets smoother and the unlucky 25.9% disappears. The same script ran with 10,000 bits per noise level instead of 1,000, still one key pair per level.

| Noise | 32 rows | 128 rows |
| --- | --- | --- |
| ±1 to ±50 | 100% | 100% |
| ±100 | 100% | 97.2% |
| ±150 | 99.9% | 21.7% |
| ±200 | 93.2% | 64.1% |
| ±300 | 86.8% | 39.4% |
| ±500 | 77.7% | 50.1% |
| ±1000 | 49.3% | 49.8% |
| ±1664 | 50.3% | 50.6% |

![Noise experiment, 10,000 bits per level](../figures/noise_experiment_10000bits.png)

- **Half right.** The 32-row curve is smoother at low noise, because each percentage is measured about 3x more precisely.
- **The dips stayed:** 21.7% at ±150 and 39.4% at ±300 with 128 rows. Each noise level still makes one key pair, and its noise e is fixed before any bit is encrypted, so more bits only measure an unlucky key more precisely. Keys can be lucky too: 77.7% at ±500 with 32 rows, far above the roughly 55% average.

| Source of randomness | What it is | Smoothed by |
| --- | --- | --- |
| Bit to bit | which rows Bob picks each time | more bits |
| Key to key | the noise e fixed in each key pair | more key pairs |

### Averaged over 100 key pairs

With 100 key pairs per noise level (200 bits each, 20,000 bits in all), the curves are smooth, never dip below 50%, and confirm the 2x rule: 93.5% for 32 rows at ±200 and 93.7% for 128 rows at ±100.

My prediction: the curve would be smoother. Roughly 1 key in 100 is as unlucky as the 22% key, so each noise level still gets about one, but it is diluted among 99 normal keys and moves the average by under one point.

| Noise | 32 rows | 128 rows |
| --- | --- | --- |
| ±1 to ±50 | 100% | 100% |
| ±100 | 100% | 93.7% |
| ±150 | 97.7% | 74.7% |
| ±200 | 93.5% | 62.0% |
| ±300 | 78.1% | 53.0% |
| ±500 | 56.5% | 50.0% |
| ±1000 | 50.0% | 49.4% |
| ±1664 | 49.9% | 49.8% |

![Noise experiment averaged over 100 key pairs](../figures/noise_experiment_averaged.png)

### What makes a key unlucky

A bad key has no unusual single value: every noise stays inside ±150. Its noise leans to one side. In one example with 128 rows, 72 values were positive and 56 negative, an average of +18.9 that adds up to a total of +2,421. Bob collects about half the total, around +1,200, which is past the 832 line, so most bits flip: decryption was right only 23% of the time, worse than guessing, because the error always pushes the same way. A total of about 2,400 is roughly one key in 100. Only e matters here: s and A cancel out completely.

### Learning log

My worst-case formula (m × noise < q/4) is a real guarantee, but failures start much later because random noise cancels out: its total grows with the square root of the number of rows. One key pair can be unlucky, because its noise is fixed when the keys are made, so a fair test averages over many keys. Real schemes like ML-KEM accept a tiny failure chance (about 1 in 2^164 for ML-KEM-768) instead of the worst-case guarantee.

There are two kinds of randomness: which rows Bob picks (smoothed by more bits) and the noise fixed in each key (smoothed only by more keys). A key goes bad when its noise leans one way, and a consistent push like that is worse than random guessing.

### Decryption failures in real systems

A failure in a real system never shows up as a wrong pixel: it ends a key exchange cleanly, and the failure rate is kept tiny mainly because attackers could use failures to learn the secret key.

**Where a failure could happen.** ML-KEM is used once, to agree on a 32-byte shared key. The messages, photos and calls are then encrypted with a symmetric cipher such as AES-GCM or ChaCha20-Poly1305, which has no noise and never fails at random. So a failure can only happen in that one key exchange.

**What happens if it does.** Alice and Bob end up with different keys. ML-KEM also re-encrypts what it decrypted and compares; on a mismatch it hands Alice a random-looking key instead of the broken result. The next message then fails its authentication tag and is rejected whole, and the app or browser simply sets up a fresh key exchange. For ML-KEM-768 the chance is about 1 in 2^164, far rarer than a cosmic ray flipping a bit in memory.

**Why it still has to be so small: attackers.** An attacker can send Alice carefully crafted ciphertexts and watch which ones fail to decrypt. Each failure leaks a little information about her secret key, and enough of them can reveal it. These are decryption failure attacks. Two defences work together:

- **A failure rate too low to exploit.** An attacker could never gather enough failures to learn anything useful.
- **Failures that look like nothing happened.** The re-encryption check turns a failure into a random-looking key, so the attacker cannot tell a failure from a success.

This links to the unlucky keys found in the noise experiment: ML-KEM draws its noise from a small, carefully shaped distribution and proves its failure rate across every possible key, so no key can be a one-in-100 dud.

**Learning log.** A decryption failure is not a nuisance but a leak: it tells an attacker something about the secret. That is why real schemes care about failure rates far below anything that would ever happen by chance.

### Progress

- [x] Phase 1: Clock math
- [x] Phase 2: Build toy LWE
- [ ] Phase 3: Break my own scheme
- [ ] Phase 4: Benchmark the real thing
- [ ] Phase 5: Catch it in the wild
- [ ] Final write-up

## Phase 3: Breaking it by hand (in progress)

Without noise, Gaussian elimination mod q recovers the secret key from the public key alone; with noise of only ±1, the same steps give a completely wrong answer.

### The recipe

Gaussian elimination mod q works like the ordinary version, with one change: never divide. Every step is one of three moves:

1. Subtract a multiple of one equation from another to remove a variable.
2. Wrap every negative number into 0 to q − 1.
3. Divide by multiplying with the modular inverse. Never write a fraction.

### Part A: no noise

Same A and secret as in Phase 2 (q = 17, s = (3, 5)), with the noise-free public key b = (7, 0, 16). Eve uses rows 1 and 2:

| Step | Work | Result |
| --- | --- | --- |
| Remove s₁ | equation 2 − 2 × equation 1: −13·s₂ ≡ −14 | wrap: 4·s₂ ≡ 3 |
| Solve for s₂ | multiply by 13, the inverse of 4 (4 × 13 = 52 ≡ 1): 39 mod 17 | s₂ = 5 |
| Back-substitute | 2·s₁ ≡ 7 − 35 = −28 ≡ 6; multiply by 9, the inverse of 2: 54 mod 17 | s₁ = 3 |
| Check row 3 | 6·3 + 3·5 = 33 ≡ 16 = b₃ | correct |

My first attempt went wrong in two places: a sign slipped (the right side is −14, not +14), and I wrote fractions (−14/13) instead of multiplying by inverses. Clock math has no fractions.

### Part B: with ±1 noise

The real public key b = (8, 16, 0), with noise (+1, −1, +1), through the same steps:

| Step | Work | Result |
| --- | --- | --- |
| Remove s₁ | right side: 16 − 2 × 8 = 0, so 4·s₂ ≡ 0 | s₂ = 0 |
| Back-substitute | 2·s₁ ≡ 8; multiply by 9: 72 mod 17 | s₁ = 4 |
| Check row 3 | 6·4 + 3·0 = 24 ≡ 7, but b₃ = 0 | wrong |

Eve gets s = (4, 0) instead of (3, 5): not close, completely different. Elimination multiplies the errors (2 × equation 1, then × 13), and then they wrap around the clock, so a small error can land anywhere.

![Phase 3 elimination by hand](paper/phase3_elimination_by_hand.jpg)

### Is ±1 noise enough?

Only against this attack. Eve can also guess every noise combination: she needs only n equations, removes the guessed noise, solves cleanly and checks the answer against the extra rows.

| Secret length n | Noise guesses | Effort |
| --- | --- | --- |
| 2 (paper example, ±1) | 3² = 9 | seconds by hand |
| 16 (my toy code, ±1) | 3¹⁶ ≈ 43 million | seconds to minutes on a laptop |
| 768 (ML-KEM-768, ±2) | 5⁷⁶⁸ ≈ 10⁵³⁷ | impossible |

Too little noise or too few dimensions lets guessing and lattice attacks win; too much noise breaks decryption. ML-KEM-768 balances it with noise of ±2, q = 3329 and 768 dimensions.

### Learning log

Without noise, the public key is just a system of linear equations, and school algebra mod q recovers the secret. With noise as small as ±1 the same algebra produces nonsense, but small noise is only safe together with a big dimension. Next: the attack in Python at full size.

## Side experiment: NumPy vs MLX

At toy size NumPy is far faster than MLX; MLX pulls ahead only on big arrays (on my Mac’s GPU, from n = 256 when the bits are batched), and only after fixing two silent bugs that gave wrong answers with no error.

### What changed in the code

MLX’s `@` refuses whole-number matrices (“Only inexact types are supported”), so every matrix product becomes a multiply-and-sum:

| NumPy | MLX |
| --- | --- |
| `A @ s` | `(A * s).sum(axis=1)` |
| `pick @ A` | `(pick[:, None] * A).sum(axis=0)` |
| `rng.integers(0, q, size=n)` | `mx.random.randint(0, q, (n,), dtype=mx.int64)` |
| a result used in an `if` | add `.item()` to get a plain Python number |

### Three traps found

1. **Floats round the answer.** Converting to float32 to make `@` work gave the wrong A·s in 26 of 32 rows (and the wrong value mod q). float32 stores whole numbers exactly only up to 16,777,216, and the sums reached 41,705,598.
2. **int32 overflows.** MLX picks 32-bit whole numbers by default. At n = 1024 a sum can reach 1024 × 3328 × 3328 = 11,341,398,016, far past the int32 limit of 2,147,483,647. Only 489 of 1,000 bits decrypted correctly, with no error. int32 is safe only up to n = 193. Fix: `dtype=mx.int64`.
3. **Memory blow-up.** Encrypting 1,000 bits in one batch with multiply-and-sum builds a 1000 × 2048 × 1024 array at n = 1024, about 8 GB, and the run was killed.

### Timings

Median times, 1,000 bits encrypted and decrypted one at a time, after the fixes. All runs decrypted 1000/1000 correctly. Measured on a Linux cloud machine, CPU only (MLX 0.33, NumPy 2.5), not on an Apple Silicon Mac.

| Size | NumPy | MLX (int64) | MLX vs NumPy |
| --- | --- | --- | --- |
| n = 16, m = 32 (toy) | 4.4 ms | 336 ms | 78x slower |
| n = 256, m = 512 | 121 ms | 642 ms | 5x slower |
| n = 1024, m = 2048 | 24,114 ms | 2,957 ms | 8x faster |

Batched (all 1,000 bits at once), MLX was 2.9x slower at the toy size and 2.7x slower at n = 256.

### On my Mac (Apple Silicon GPU)

Same script on my Mac: macOS 27.2, MLX 0.33 on the GPU, NumPy 2.5.5, Python 3.12. All runs decrypted 1000/1000 correctly; float32 again gave the wrong sum in 20 of 32 rows.

| Size | Test | NumPy | MLX (GPU) | MLX vs NumPy |
| --- | --- | --- | --- | --- |
| n = 16 (toy) | one by one | 6.9 ms | 969 ms | 141x slower |
| n = 16 (toy) | one batch | 0.61 ms | 1.17 ms | 1.9x slower |
| n = 256 | one by one | 82 ms | 1,014 ms | 12x slower |
| n = 256 | one batch | 80 ms | 23 ms | 3.5x faster |
| n = 1024 | one by one | 2,760 ms | 1,049 ms | 2.6x faster |

MLX one by one took about 1 second for 1,000 bits at every size: roughly 1 ms per bit is the cost of sending each small job to the GPU and waiting for it, whatever the job’s size. Batching sends the GPU one big job instead, which is where it pays off.

![NumPy vs MLX on my Mac's GPU](../figures/numpy_vs_mlx.png)

The break-even line is where both libraries take the same time. Batching crosses it first, at n = 256; one bit at a time crosses only at n = 1024.

### What it means

- At toy size MLX’s fixed cost per operation dominates: launching and evaluating each small operation costs far more than the arithmetic.
- NumPy’s matrix multiply is only fast for decimals. For whole numbers it skips the optimized BLAS routines, which is why it fell behind at n = 1024.
- For crypto, exact whole-number arithmetic matters more than speed: two of the three traps gave wrong results silently. Always check correctness before timing.
- A GPU wants a few big jobs, not many small ones: on my Mac, batching turned MLX from 12x slower into 3.5x faster at n = 256.

### Learning log

Switching libraries is not just renaming functions: MLX handles integers differently, and the default types silently broke the math at larger sizes. A faster library only helps when the arrays are big; at toy size NumPy wins easily.

## Sources

- [NIST: Post-Quantum Cryptography Standardization](https://csrc.nist.gov/projects/post-quantum-cryptography/post-quantum-cryptography-standardization)
- [NIST: Additional Digital Signature Schemes](https://csrc.nist.gov/Projects/post-quantum-cryptography/post-quantum-cryptography-standardization/additional-digital-signature-schemes)
- [PostQuantum.com: NIST finalizes its post-quantum transition plan](https://postquantum.com/security-pqc/nist-ir-8547-final/)
