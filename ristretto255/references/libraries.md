# Libraries

Checked against the named releases by reading source and changelogs. Confirm the version in the target's lockfile.

## Rust `curve25519-dalek`

| Task | API |
|---|---|
| Decode | `CompressedRistretto::from_slice`, then `decompress()` |
| Encode | `compress()` |
| Canonical scalar | `Scalar::from_canonical_bytes`; returns `CtOption` from 4.0, `Option` in 3.x |
| Reduce 64 bytes | `Scalar::from_bytes_mod_order_wide` |
| Map 64 bytes | `RistrettoPoint::from_uniform_bytes` |
| Multi-scalar | `MultiscalarMul` for secrets; `VartimeMultiscalarMul` for public inputs only |

- A `CompressedRistretto` is just 32 bytes. It is not validated until `decompress()` succeeds.
- `Scalar::from_bytes_mod_order` reduces silently. `Scalar::from_bits` keeps an unreduced value. Neither is right for a scalar from a peer.

Versions ([changelog](https://github.com/dalek-cryptography/curve25519-dalek/blob/main/curve25519-dalek/CHANGELOG.md)):

- **5.1.1** fixes the AVX-512 build when `precomputed-tables` is disabled.
- **5.1.0 and 4.1.4** fix the AVX-512 IFMA backend, which returned invalid points for some valid inputs ([#934](https://github.com/dalek-cryptography/curve25519-dalek/issues/934)).
- **5.0.0** needs Rust 1.85 and `rand_core` 0.10. The `avx512` backend no longer needs nightly, so more builds can use it. `Scalar::batch_invert` became `Scalar::invert_batch`, and the `group-bits` feature was removed for soundness.
- **4.2.0** was yanked.
- **4.1.3** fixes a timing leak in scalar subtraction.

## libsodium

| Task | API |
|---|---|
| Validate | `crypto_core_ristretto255_is_valid_point`; accepts the identity |
| Map 64 bytes | `crypto_core_ristretto255_from_hash` |
| Add, subtract | `crypto_core_ristretto255_add`, `_sub` |
| Multiply | `crypto_scalarmult_ristretto255`, `_base` |
| Random scalar | `crypto_core_ristretto255_scalar_random` |
| Reduce 64 bytes | `crypto_core_ristretto255_scalar_reduce` |

- The multiply functions clear the scalar's top bit and do not check that it is below `l`. Compare it with `l` yourself before use ([source](https://github.com/jedisct1/libsodium/blob/1.0.23-RELEASE/src/libsodium/crypto_scalarmult/ristretto255/ref10/scalarmult_ristretto255_ref10.c)).
- Multiplication returns `-1` both for an invalid point and for an identity result. The second case is libsodium's own policy. If the protocol treats them differently, validate the point first.
- The ed25519 functions in the same library are not interchangeable with these.
- 1.0.23 removes WebAssembly/WASI support. In the JavaScript build 64-bit arguments are `BigInt`, which needs wrappers 0.9.0 or later.

## Go `github.com/gtank/ristretto255`

In v0.2.0 use `SetCanonicalBytes`, `SetUniformBytes` (64 bytes), `Bytes`, `NewIdentityElement` and `NewGeneratorElement`. The older `Decode`, `Encode`, `FromUniformBytes`, `NewElement`, `Zero` and `Base` still work but will be removed before v1.0.0. `Scalar.Invert` of zero is undefined, so check first. `VarTime...` functions are for public inputs only. [API](https://pkg.go.dev/github.com/gtank/ristretto255)

## Other libraries

Require a separate element type, strict decoding, a canonical scalar check, 64-byte reduction, constant-time multiplication, the 64-byte map and RFC 9496 vectors. A generic Ed25519 or Edwards API is not a substitute.
