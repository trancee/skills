# Suites, PSKs, early data and fallback

Source: [Noise revision 34](https://noiseprotocol.org/noise.html).

## Suites

- DH: `25519`, `448`. Cipher: `ChaChaPoly`, `AESGCM`. Hash: `SHA256`, `SHA512`, `BLAKE2s`, `BLAKE2b`. Use `448` with a 512-bit hash.
- Use `AESGCM` only with constant-time or hardware AES, and send at most 2^56 bytes under one key.
- The 96-bit nonce is 32 zero bits followed by the counter: **little-endian for ChaChaPoly, big-endian for AESGCM**.
- A protocol name no longer than the hash output is padded with zeros to that length. A longer name is hashed. Names have at most 255 bytes, and case and modifier order matter.
- An invalid public key gives an all-zero DH output. The specification allows libraries to reject it or continue, so peers can differ in where they fail. This is also why knowing a public key must never count as authentication.
- Use a static key with one hash function only, and only for Noise.

## PSK modifiers

- A PSK is exactly 32 bytes with full entropy. A password or token is not a PSK, and hashing it does not add entropy.
- `psk0` goes at the start of message 1. `pskN` goes at the end of message N. Supply several PSKs in token order.
- A side may encrypt under a PSK only after it has sent its own new ephemeral key. Valid patterns already guarantee this; custom ones can break it and reuse keys.

## Early data

In `NK`, `IK` and similar patterns the first message can carry an encrypted payload. An attacker can replay that whole message. Allow only requests that are safe to repeat, or reject repeated ephemeral keys on the server.

Early payloads also lack full forward secrecy: a later leak of the responder's static key exposes them.

## Fallback (Noise Pipes)

1. The client tries `IK` with a cached server key.
2. If the server cannot decrypt, it starts `XXfallback`. The roles swap, and the client's first ephemeral key becomes a pre-message.
3. Message types must tell the peers which handshake is running.

This needs library support for the exact modifier. Do not imitate it by continuing with a failed handshake state or by reusing its ephemeral key. Without support, start a new `XX` handshake with a new ephemeral key.

## Half-duplex mode

The specification allows one cipher state for both directions if the peers strictly alternate. Two simultaneous sends then reuse a nonce. Use the normal two-state transport.

## Vectors

Vector files list `protocol_name`, both sides' prologues, static and ephemeral keys, PSKs, and alternating payload and ciphertext messages. The format is described in the [Noise wiki](https://github.com/noiseprotocol/noise_wiki/wiki/Test-vectors). Pin the source commit. Vectors inject ephemerals, so keep that constructor out of production builds.
