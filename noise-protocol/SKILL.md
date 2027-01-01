---
name: noise-protocol
description: "Use for Noise handshake patterns, suites, peer authentication, key and PSK setup, prologue binding, fallback, framing, rekey and vector interoperability. Not for TLS or QUIC."
compatibility: "Targets Noise Protocol Framework revision 34. The specification is official; revision-34 deferred patterns are unstable. Library support, extensions, fallback, algorithms, and test-vector formats vary by implementation. Helper requires Python 3.11+."
metadata:
  category: "cryptography"
  author: "Philipp Grosswiler"
  tags: "crypto-integration"
  source: "https://noiseprotocol.org/noise.html"
  sourceVersion: "Noise Protocol Framework revision 34 (2018-07-11); snow v0.10.3"
  createdBy: "github-copilot/gpt-5.6-sol"
  createdAt: "2026-08-30T17:56:22+02:00"
  updatedBy: "github-copilot/claude-opus-5.6"
  updatedAt: "2027-01-01T16:04:06+01:00"
---

# Noise Protocol

## Purpose

Integrate or review a Noise handshake: pick the pattern, feed it the right keys and context, and run the transport without reusing a nonce.

## Prerequisites

Know both roles, which static keys each side already has, who decides that a key is trusted, and the library version with its supported features. The inspector needs Python 3.11+.

## Limitations

Revision 34 of the [specification](https://noiseprotocol.org/noise.html) is current. Its deferred patterns are marked unstable. Noise does not decide whom to trust, and it has no framing, message types or session end. This skill does not cover designing new patterns or ratchets.

## Check snow's version first

Rust `snow` had three advisories in 2026. Use **0.10.3 or later**. For details and the 0.9 line, read [references/snow.md](references/snow.md).

- **Key and nonce reuse, up to 0.10.1** (fixed in 0.10.2 and 0.9.7): retrying `write_message` after an error, such as a buffer that is too small, can encrypt two messages under the same key and nonce. On affected versions discard the handshake after any error.
- **Wrong key accepted silently, 0.9.0 and later** (fixed in 0.10.3): a 31-byte X25519 private key is padded with zero and used. Check for exactly 32 bytes yourself.
- snow's README still says it has had no formal audit. It does not implement the `fallback` modifier.

## Choose the pattern

Decide from what each side knows before the first message. Common interactive choices:

| Pattern | Known in advance | Authenticated | Note |
|---|---|---|---|
| `NN` | Nothing | Nobody | Open to an active attacker |
| `NK` | Responder key | Responder | First payload can be replayed |
| `NX` | Nothing | Responder | |
| `XX` | Nothing | Both | Usual choice for mutual authentication |
| `XK` | Responder key | Both | Hides the initiator's key better than `IK` |
| `IK` | Responder key | Both | One round trip; weaker identity hiding; first payload can be replayed |
| `KK` | Both keys | Both | Both keys must be provisioned and rotated |

One-way patterns are `N`, `K` and `X`. See [references/protocol-details.md](references/protocol-details.md) for suites, PSKs, early data and fallback. Look up the security of each handshake payload in section 7 of the specification before you put data in it.

Write the full name, such as `Noise_XX_25519_ChaChaPoly_BLAKE2s`. Both peers must use exactly the same bytes.

## Available Scripts

Finn code mode: if `run_script` lists `bash`, set `code` to `bash(command=...)` with the shell example and its required working directory. Otherwise use the CLI directly. Stop on denial.

From the skill package, inventory protocol names and library callsites in the target checkout:

```bash
python3 scripts/inspect-project.py --root /path/to/target/project --json
```

## Handshake rules

1. **Decide trust yourself.** Noise proves that the peer holds the private key for a static key. Your code must decide whether that key is acceptable, by pin, allowlist, certificate or first use. Do this before sending application data.
2. **Put negotiation in the prologue.** If peers negotiate versions or suites before Noise starts, hash those exact bytes as the prologue. Otherwise an attacker can force a downgrade. The prologue adds no secrecy; use a PSK for that.
3. **Use a new ephemeral key for every handshake.** Never let test code that injects ephemerals reach production.
4. **After any failure, delete the handshake state** and start again. Never retry on the same state.
5. **After the handshake, keep the two transport states apart.** The first from `Split()` is initiator to responder, the second responder to initiator. One-way patterns discard the second.
6. **Bind to `h`, not to `ck` or a key.** Higher-layer authentication that depends on the channel must use the handshake hash.

## Transport rules

- A Noise message is at most 65,535 bytes, so a transport plaintext is at most 65,519. Handshake payloads are smaller because of keys and tags.
- Noise messages carry no length. On a stream, send a 16-bit big-endian length first.
- Send an explicit authenticated end message. Without it, an attacker can cut the stream and it looks like a normal close.
- On a stream, close the session when decryption fails.
- Use each nonce once per direction. Nonce `2^64-1` is reserved. **`Rekey()` changes the key but does not reset the nonce**, and both sides must do it at the same message.
- For datagrams, send the nonce with each message and use the library's stateless or explicit-nonce API. Check the replay window, decrypt, and mark the nonce as seen **only after** decryption succeeds.

## Test before making a claim

- Run published vectors for the exact protocol name, then test against an independent implementation. Compare every message and the final handshake hash.
- Change one input at a time: prologue, PSK, static key, role, one ciphertext bit. Each must fail.
- Test an error followed by a retry, a wrong key length, a replayed datagram and a cut stream.

If peers fail at the first encrypted message, compare the protocol name, prologue bytes, PSK position and roles before looking at the cryptography. With your own primitives, also check the nonce encoding: it is little-endian for ChaChaPoly and big-endian for AESGCM.

Use `wycheproof` or `nist-cavp` for the primitives and `ristretto255` for Ristretto.

## Example

A mobile app ships with the server's public key and users have device keys: use `Noise_XK_25519_ChaChaPoly_SHA256`. The app pins the server key. The server looks up the device key from message 3 in its account table before it accepts application data. The prologue contains the app protocol version.
