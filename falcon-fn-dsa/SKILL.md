---
name: falcon-fn-dsa
description: "Use for Falcon-512/1024 or provisional FN-DSA signing, verification, encodings, vectors, sampler and RNG correctness, interoperability and migration. Not for ML-DSA or SLH-DSA."
compatibility: "Covers Falcon v1.2 and provisional pornin/c-fn-dsa at pinned revisions. FIPS 206 remains in development as of 2026-09-06; c-fn-dsa is a best-guess implementation with no compatibility promise before version 1.0 after final FIPS 206. PQClean is archived. Inspector requires Python 3.11+."
metadata:
  category: "cryptography"
  author: "Philipp Grosswiler"
  tags: "crypto-integration"
  source: "https://github.com/pornin/c-fn-dsa"
  sourceVersion: "pornin/c-fn-dsa@1b858880dcac091b5e5f84f0e4d8617c35ba1392; Falcon v1.2; NIST FIPS 206 status checked 2027-01-01"
  createdBy: "github-copilot/gpt-5.6-sol"
  createdAt: "2026-09-05T15:32:36+02:00"
  updatedBy: "github-copilot/claude-opus-5.6"
  updatedAt: "2027-01-01T16:01:22+01:00"
---

# Falcon and FN-DSA

## Purpose

Integrate, review or migrate Falcon v1.2 or provisional FN-DSA signatures with the right format, randomness and claims.

## Prerequisites

Know the library commit, parameter set, signature format and the peer's exact version. Signing needs a random source that reports failure. The inspector needs Python 3.11+.

## Limitations

FIPS 206 is not published, not even as a draft (checked 2027-01-01). No implementation is final or FIPS-conformant FN-DSA. This skill does not cover cryptanalysis or custom variants.

## Identify the contract first

There are at least three incompatible formats, and sizes do not distinguish them. Public keys and signatures have the same length in all of them.

| Contract | Encoding |
|---|---|
| Falcon v1.2 | Big-endian, plain public key, signature coefficient limit 2047 |
| c-fn-dsa before 2026-07-22 | Earlier provisional format |
| c-fn-dsa from 2026-07-22 | Little-endian, NTT public key, coefficient limit 840, ML-DSA-style `mu` |

Keys, signatures and vectors from one contract do not work in another. Name the algorithm, version or commit, parameter set, signature format, context and prehash mode in the protocol. If any of these is missing, settle it before writing code.

Read [references/status-parameters.md](references/status-parameters.md) for sizes, the full 2026-07-22 change list and how to recheck FIPS 206.

## Choose an implementation

- **Provisional FN-DSA:** [pornin/c-fn-dsa](https://github.com/pornin/c-fn-dsa) at a pinned commit, or [pornin/rust-fn-dsa](https://github.com/pornin/rust-fn-dsa). The author calls it a best guess and promises no compatibility before version 1.0, which will follow the final standard. Do not store long-lived keys or signatures in this format.
- **Falcon v1.2:** the official source dated **2021-11-01 or later**. Older copies have faulty PRNG seeding in `shake256_init_prng_from_seed()` and `shake256_init_prng_from_system()`.
- **PQClean:** archived and unmaintained. Do not start new work on it. Give existing copies an owner and a migration plan.
- **Production signatures today:** ML-DSA (FIPS 204) is final. Recommend it unless Falcon's small signatures are essential.

## Available Scripts

Finn code mode: if `run_script` lists `bash`, set `code` to `bash(command=...)` with the shell example and its required working directory. Otherwise use the CLI directly. Stop on denial.

From the skill package, list algorithm names, API calls and source pins in the target checkout. Findings are leads to inspect, not verdicts:

```bash
python3 scripts/inspect-project.py --root /path/to/target/project --json
```

## Rules that protect keys

1. Use fresh randomness for every signature. Two Falcon signatures with the same salt and different Gaussian samples can reveal the private key. Treat a repeated salt, or unexpected deterministic output, as a possible key compromise.
2. Never add deterministic signing or derive the seed only from the key and message.
3. Check the return value. c-fn-dsa returns `0` on failure, and `fndsa_keygen` then fills both key buffers with zeros.
4. Store the encoded signing key, not its seed. Seeded key generation is not fully specified and may change between versions.
5. For Falcon v1.2, pass an explicit signature type to verification. `sig_type = 0` accepts any format, so one signature has several valid encodings.
6. Reject `logn` below 9. Those sizes exist for tests and have no useful security.
7. Do not replace the sampler, the FFT or the rejection bounds, and do not build with fast-math. Small errors still produce valid signatures while leaking the key.

API details are in [references/integration-encoding.md](references/integration-encoding.md). Read [references/implementation-security.md](references/implementation-security.md) before changing or porting signing code, or making a constant-time claim.

## Test before making a claim

- Run the Falcon v1.2 known-answer tests, and the SamplerZ vectors if the sampler is custom. For c-fn-dsa, run the vectors of the pinned commit and call them provisional.
- Run them on each target and on both the native and the emulated floating-point build.
- Reject changed or truncated input, trailing bytes, non-canonical coefficients, nonzero padding, and a wrong context, prehash mode or parameter set.
- Sign the same message twice. Both signatures must verify and their salts must differ.
- c-fn-dsa and rust-fn-dsa share an author and reproduce the same vectors. Agreement between them is not independent interoperability.

Passing vectors is not FIPS validation. Use `nist-cavp` for ACVP material and `wycheproof` for malformed-input corpora.

## Examples

- "Our c-fn-dsa signatures stopped verifying after an update": compare both commits with the 2026-07-22 change. Old keys and signatures need an explicit migration, not a parser workaround.
- "Make our product FIPS 206 compliant": explain that the standard does not exist yet. Offer ML-DSA now, or an experiment labeled with the exact c-fn-dsa commit.
