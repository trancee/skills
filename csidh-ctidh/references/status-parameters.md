# Constructions, sizes and source pins

Checked 2027-01-01. CSIDH-family schemes are research proposals, not NIST or IETF standards.

## What each name means

| Name | Meaning |
|---|---|
| CSIDH | Commutative supersingular-isogeny group action, used as a non-interactive key exchange |
| CTIDH | A variant with its own key space and a batching algorithm designed for constant time |
| dCSIDH, dCTIDH | Later variants designed without dummy operations; dCTIDH is also deterministic |
| VeluSqrt | A faster way to compute large-degree isogenies. It is an optimization, not a protocol or a security upgrade |
| SIDH, SIKE | Different schemes, broken. Out of scope |
| SQIsign | A signature scheme. Out of scope |

Identify an implementation by construction, source commit, prime and small-prime list, exponent bounds, public-key encoding and validation algorithm. A bit size alone does not do this.

## highctidh

- Repository: https://codeberg.org/vula/highctidh. The root README points to `src/README.md`, which holds the security notice quoted in [SKILL.md](../SKILL.md).
- Latest release checked: `v1.0.2026101300` at `15e284352a9db95838744cbfe9fe7c570b262d17` (2026-10-13), also on PyPI. The previous release was `v1.0.2025051200`.
- License: public domain, for the original and the fork.

| Field size | Public key | Private key |
|---:|---:|---:|
| 511 | 64 bytes | 74 bytes |
| 512 | 64 bytes | 74 bytes |
| 1024 | 128 bytes | 130 bytes |
| 2048 | 256 bytes | 231 bytes |

511 and 512 have the same key sizes but are different parameter sets. Length cannot tell them apart.

The original archive, `high-ctidh-20210523`, needs an x86-64 CPU with ADX (Broadwell or Zen and later) and a Linux, clang and Valgrind environment. Use the fork for other platforms.

## dCTIDH

https://github.com/PaZeZeVaAt/dCTIDH at `ec5df98c28248b6a5d47faac07737a37d17328db` (2025-07-24, CC0-1.0) is auxiliary material for [ePrint 2025/107](https://eprint.iacr.org/2025/107). It builds three sets: `2047m1l226`, `2047m4l205` and `2047m6l194`. It needs ADX and was tested with GCC 12 on Debian 12. Its constant-time instrumentation is off by default; enable it with `-DENABLE_CT_TESTING=ON`. Default benchmarks take several hours.

It builds on [kemtls-secsidh](https://github.com/kemtls-secsidh), the code for the 2023 high-security CSIDH study, which is archived. That study evaluated primes from about 2048 to 9216 bits and reported handshakes of tens of seconds for conservative sets.

## sina1777/CSIDH hardware model

At `770d2a198e109f30014af87ae38502f03c61203a`, `SW/` is a modified C model for checking the repository's FPGA/ASIC accelerator ([arXiv:2508.11082](https://arxiv.org/abs/2508.11082)). It is not the reference CSIDH implementation.

- **Not constant-time.** `SW/csidh.c` says it is "totally not constant-time" and branches on secret exponents, although other repository text suggests otherwise.
- `p512` and `p1024` are really 511-bit and 1020-bit fields with their own prime lists and bounds.
- The repository commits built files, `SW/libcsidh.so` and `SW/main`. Ignore them and rebuild from source.
- There is no root license file. The README attributes the model to modified public-domain code. Resolve this before copying or redistributing.
- It prints private keys, contains hard-coded private vectors, and exits the process if `/dev/urandom` fails. Remove all three before using real secrets.
- It builds with `-march=native -O3 -DNDEBUG`, so the result depends on the build machine and assertions are off.
- `csidh()` combines validation and action, so callers get no separate validated-key type.

Matching outputs prove functional agreement only, not side-channel safety.

## Security level

Published quantum estimates for CSIDH-512 disagree widely, because they depend on how query cost, circuit depth and quantum memory are counted. Never repeat "128-bit" from the original paper without naming the estimate, its cost model and its date. The evaluation material at https://quantum.isogeny.org/ explains the cost of one action on a quantum computer.

Do not change the prime list or exponent bounds to gain speed while keeping the old parameter name. That creates a new, unreviewed parameter set.

Other sources: https://csidh.isogeny.org/, https://ctidh.isogeny.org/, https://velusqrt.isogeny.org/
