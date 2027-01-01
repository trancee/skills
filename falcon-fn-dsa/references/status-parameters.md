# Status, sizes and formats

## Status (checked 2027-01-01)

- FIPS 203, 204 and 205 are final. NIST still lists FIPS 206 as in development, and no draft is available.
- Recheck the [NIST PQC page](https://csrc.nist.gov/projects/post-quantum-cryptography/post-quantum-cryptography-standardization) and the [FIPS index](https://csrc.nist.gov/publications/fips) before any standards claim. If a draft or final FIPS 206 exists, compare it line by line with the pinned code. Do not assume c-fn-dsa guessed correctly.
- Falcon's specification is v1.2 (2020-01-10). Its corrected reference source is dated 2021-11-01.

## Sizes

| | `logn` | Level | Public key | Signature |
|---|---:|---:|---:|---:|
| Falcon-512, padded | 9 | 1 | 897 bytes | 666 bytes |
| Falcon-1024, padded | 10 | 5 | 1,793 bytes | 1,280 bytes |
| c-fn-dsa 512 | 9 | 1 | 897 bytes | 666 bytes |
| c-fn-dsa 1024 | 10 | 5 | 1,793 bytes | 1,280 bytes |

c-fn-dsa signing keys are 1,345 and 2,369 bytes, which is 64 bytes more than Falcon v1.2. Falcon's compressed signatures vary in length, and its CT signatures are fixed and larger than padded ones. Take buffer sizes from the library's macros.

A Falcon v1.2 signature contains a header with the degree and encoding, a 40-byte salt, the encoded `s2`, and zero padding in padded format. Each polynomial has one valid encoding. Reject negative zero, nonzero unused bits and padding, and trailing data.

## c-fn-dsa from 2026-07-22

Commit `bab31dd5086f` changed the format to the author's best guess of FIPS 206. Source: [README](https://github.com/pornin/c-fn-dsa/blob/1b858880dcac091b5e5f84f0e4d8617c35ba1392/README.md). Changes from Falcon and from earlier versions of this code:

- Public keys, private keys and hash-to-point sampling are little-endian.
- Public keys are in NTT format.
- The maximum signature coefficient is 840, down from 2047.
- The message is first reduced to a 64-byte `mu`, computed as in ML-DSA. This covers raw, prehashed and external-`mu` signing.
- `mu` includes a 64-byte SHAKE256 hash of the public key. The private key now stores that hash.
- Signing draws a new 40-byte seed for each attempt. The key-generation seed is 32 bytes.
- The base sampler uses 79 random bits instead of 72.
- SHAKE256x4 support was removed because it broke vector reproducibility.

Later fixes at the reviewed pin: an incorrect `_BitScanForward` call for MSVC (2026-08-27), and a norm-conversion function that builds with emulated floating point need (2026-09-21).

These choices follow a [NIST presentation from September 2025](https://csrc.nist.gov/presentations/2025/fips-206-fn-dsa-falcon). It also previewed randomized-only signing, no export of key seeds, and exact operation order without fused multiply-add. A presentation is not a standard.

Other sources: [Falcon project](https://falcon-sign.info/), [Falcon v1.2](https://falcon-sign.info/falcon.pdf), [PQClean archive notice](https://github.com/PQClean/PQClean)
