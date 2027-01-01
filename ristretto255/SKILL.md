---
name: ristretto255
description: "Use for ristretto255 integration, RFC 9496 encoding and scalars, RFC 9380 hash-to-group, constant-time operations and vector checks. Not for raw Ed25519/X25519 or decaf448."
metadata:
  category: "cryptography"
  author: "Philipp Grosswiler"
  tags: "crypto-integration"
  source: "https://ristretto.group/"
  sourceVersion: "RFC 9496 (December 2023); curve25519-dalek 5.1.1 and 4.1.4; gtank/ristretto255 v0.2.0; libsodium 1.0.23"
  createdBy: "github-copilot/gpt-5.6-sol"
  createdAt: "2026-08-28T19:45:01+02:00"
  updatedBy: "github-copilot/claude-opus-5.6"
  updatedAt: "2027-01-01T16:04:08+01:00"
---

# ristretto255

## Purpose

Integrate or review ristretto255 (RFC 9496) through a library's element and scalar types, with strict encodings and correct protocol binding.

## Prerequisites

Know the library version, the target and the protocol's rules for hashing, scalars, the identity element and transcripts. The vector checker needs Python 3 and a small adapter around your library.

## Limitations

The checker runs representative vectors, not the full RFC suite. Passing vectors says nothing about constant-time behavior or protocol security. Ristretto is a prime-order group, not a complete protocol.

## Check the library version first

- **Rust `curve25519-dalek`:** use 5.1.0+ or 4.1.4+. Earlier versions with the AVX-512 IFMA backend return **wrong points for some valid inputs** ([changelog](https://github.com/dalek-cryptography/curve25519-dalek/blob/main/curve25519-dalek/CHANGELOG.md)). Versions before 4.1.3 also leak timing in scalar subtraction.
- **libsodium:** scalar multiplication **silently clears the top bit** of the scalar. There is no function that checks whether a ristretto255 scalar is canonical.
- **Go `gtank/ristretto255`:** v0.2.0 deprecates `Decode`, `Encode` and `FromUniformBytes`.

Function names, upgrade notes and traps per library are in [references/libraries.md](references/libraries.md). Prefer these libraries to new code. Read [references/implementation.md](references/implementation.md) only to write or audit the group itself.

## Rules for inputs

| Input | Rule |
|---|---|
| Element | Exactly 32 bytes, strict decode. Never mask the high bit first |
| Identity | 32 zero bytes, a **valid** encoding. If the protocol forbids it, reject it after decoding |
| Scalar from a peer | Accept only `0 <= s < l`. Reject other values; do not reduce them |
| Scalar from a hash or RNG | Reduce 64 uniform bytes, little-endian, modulo `l` |
| Random or hashed element | Map 64 uniform bytes. Do not try random 32-byte strings until one decodes |

- Never clamp a ristretto255 scalar. Clamping is for X25519 and Ed25519 keys.
- Never convert from or to Ed25519 or X25519 encodings, and do not reuse their key pairs.
- Do not multiply by the cofactor. The group already has prime order.
- Compare elements with the library's equality or their canonical encodings, never with internal Edwards coordinates.
- Use variable-time functions only when every input is public.

## Hash to group

There are two different constructions, and both look reasonable:

```text
RFC 9380:  map(expand_message_xmd(SHA-512, msg, DST, 64))
Legacy:    map(SHA-512(msg))
```

They give different points. Library helpers such as dalek's `hash_from_bytes::<Sha512>` use the legacy form, without domain separation. For new protocols use RFC 9380 `ristretto255_XMD:SHA-512_R255MAP_RO_` with a nonempty DST that is unique to the protocol, version and purpose. Use the legacy form only if an existing protocol requires it.

The 64-byte map is many-to-one. It is not a commitment, and the input cannot be recovered from the point.

## Shared secrets

Decode the peer element strictly, apply the identity rule, multiply in constant time, encode the result, then pass it through the protocol's KDF with the full transcript. Never use the encoded element directly as a key.

The transcript needs unambiguous lengths and must cover protocol and suite versions, roles, all public elements and associated data. Authentication, key confirmation and forward secrecy come from the protocol, not from the group. If its specification does not define these points, get them defined before writing code.

## Available Scripts

Finn code mode: if `run_script` lists `bash`, set `code` to `bash(command=...)` with the shell example and its required working directory. Otherwise use the CLI directly. Stop on denial.

Run from the skill package. Pass only reviewed adapter argv after `--`:

```bash
python3 scripts/check-vectors.py -- path/to/adapter [args...]
```

The adapter reads one JSON request per line and writes one JSON response per line, as defined in [assets/vector-adapter.json](assets/vector-adapter.json). Write diagnostics to stderr. The default limit is 5 seconds per request (`--timeout SECONDS` before `--`), and a reply may be at most 4,096 bytes including the newline.

## Test before making a claim

- All of RFC 9496 Appendix A: generator multiples, every invalid encoding and every 64-byte map vector.
- RFC 9380 vectors separately, if you hash messages.
- Non-canonical scalars `l`, `l + 1` and all `0xff`, which libraries handle differently.
- The identity as a peer element, against the protocol's rule.

If only the map vectors fail, check that both halves are mapped and added. If only hashing fails, check the DST and the 64-byte length.

## Example

A Rust service receives a 32-byte peer element and a 32-byte scalar. Use `CompressedRistretto::from_slice(bytes)?.decompress()` and treat `None` as a rejection. Use `Scalar::from_canonical_bytes`, not `from_bytes_mod_order`, which accepts any value and reduces it silently.
