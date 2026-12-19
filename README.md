# Build It, Break It, Benchmark It: learning post-quantum cryptography

A hands-on learning project: I am building the math behind ML-KEM, NIST's post-quantum key-exchange standard, from scratch, breaking it, and measuring it. Everything here is for learning only; never use this code to protect real data.

## Why

Today's public-key cryptography (RSA and elliptic curves) can be broken by a large enough quantum computer, and attackers can record traffic now to decrypt it later. NIST standardized replacements in 2024. ML-KEM is built on a problem called Learning With Errors (LWE): hide a secret inside linear equations mod q and add a little noise to each one. This repository follows my path from modular arithmetic to stress-testing and attacking my own toy version of LWE.

## Progress

| Phase | Goal | Status |
| --- | --- | --- |
| 1. Clock math | Modular arithmetic and inverses mod a prime | Done |
| 2. Build toy LWE | Regev's LWE encryption in NumPy, plus a noise experiment | Done |
| 3. Break it | Recover the secret with Gaussian elimination; show why noise stops it | By hand done, code next |
| 4. Benchmark | Real ML-KEM and ML-DSA (liboqs) vs RSA and ECC | Planned |
| 5. In the wild | Find the hybrid post-quantum key share in a TLS handshake with Wireshark | Planned |

The full challenge statement, worked examples, results and learning log are in [journal/LEARNING_JOURNAL.md](journal/LEARNING_JOURNAL.md).

## Findings so far

**Noise is the whole security.** Without noise, Gaussian elimination mod 17 recovered the secret (3, 5) from the public key by hand. With noise of only ±1, the same steps returned (4, 0): elimination multiplies the errors and they wrap around the clock.

**Random noise cancels out.** My prediction was a worst-case formula: decryption can fail once rows × noise > q/4. That is a real guarantee (safe up to ±26 for 32 rows), but failures only started around ±150, because the total of random noise grows with the square root of the number of rows. Four times the rows broke at half the noise: 93.5% at ±200 with 32 rows, 93.7% at ±100 with 128 rows.

![Noise experiment averaged over 100 key pairs](figures/noise_experiment_averaged.png)

**One unlucky key can be worse than guessing.** With one key pair per noise level, one key decrypted only 22% of bits correctly. Its noise values all looked normal, but they leaned one way (72 positive, 56 negative), so every encryption was pushed past the q/4 line. More bits did not fix it; averaging over many key pairs did.

**Decryption failures are leaks.** Real systems use ML-KEM once to agree on a key and AES for the data, so a failure is caught and retried, never shown as corrupted data. The failure rate is still kept near 1 in 2^164 because attackers can learn the secret key from failures.

**Small noise needs a big dimension.** With a 16-number secret and ±1 noise, an attacker can try all 3^16 (about 43 million) noise combinations. ML-KEM-768 uses ±2 noise but 768 dimensions: about 10^537 combinations.

**A GPU wants big jobs.** On an Apple Silicon GPU, MLX was 141x slower than NumPy one bit at a time at toy size, and 3.5x faster when 1,000 bits were batched at n = 256. MLX also exposed two silent bugs: float32 rounding and int32 overflow gave wrong answers with no error.

![NumPy vs MLX](figures/numpy_vs_mlx.png)

## Repository layout

```
code/
  toy_lwe.py              Toy LWE: keygen, encrypt, decrypt (NumPy)
  toy_lwe_mlx.py          The same scheme in Apple MLX
  noise_experiment.py     Decryption success vs noise for 32 and 128 rows
  compare_numpy_mlx.py    NumPy vs MLX benchmark at three problem sizes
journal/
  LEARNING_JOURNAL.md     Full learning log: challenge, theory, practice, results
  paper/                  Photos of the worked examples done by hand
figures/                  Charts from the experiments
presentation/
  part1/                  Slides: the idea behind LWE and the Alice and Bob process
  part2/                  Slides: stress it, break it, speed it up
```

## Running the code

```
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
cd code
python toy_lwe.py               # 1000/1000 decrypted correctly
python noise_experiment.py      # edit KEYS and BITS at the top to repeat each run
python compare_numpy_mlx.py     # MLX needs an Apple Silicon Mac
```

## Sources

- [NIST Post-Quantum Cryptography Standardization](https://csrc.nist.gov/projects/post-quantum-cryptography/post-quantum-cryptography-standardization)
- [NIST Additional Digital Signature Schemes](https://csrc.nist.gov/Projects/post-quantum-cryptography/post-quantum-cryptography-standardization/additional-digital-signature-schemes)
- [Open Quantum Safe (liboqs)](https://openquantumsafe.org)
