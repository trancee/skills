---
name: csidh-ctidh
description: "Use for defensive CSIDH/CTIDH and dCSIDH/dCTIDH integration, public-key validation, key derivation, interoperable group actions and constant-time implementation. Not for SIDH/SIKE."
compatibility: "Covers pinned CSIDH-family research implementations. No CSIDH/CTIDH variant is a NIST or IETF standard. Verify exact parameters, software, CPU features and maintenance status. Inspector requires Python 3.11+."
metadata:
  category: "cryptography"
  author: "Philipp Grosswiler"
  tags: "crypto-integration"
  source: "https://isogeny.org/"
  sourceVersion: "highctidh v1.0.2026101300 @ 15e284352a9db95838744cbfe9fe7c570b262d17; PaZeZeVaAt/dCTIDH@ec5df98c28248b6a5d47faac07737a37d17328db; sina1777/CSIDH@770d2a198e109f30014af87ae38502f03c61203a; checked 2027-01-01"
  createdBy: "github-copilot/gpt-5.6-sol"
  createdAt: "2026-09-10T21:24:48+02:00"
  updatedBy: "github-copilot/claude-opus-5.6"
  updatedAt: "2027-01-01T16:00:29+01:00"
---

# CSIDH and CTIDH

## Purpose

Integrate, review or co-verify a pinned CSIDH-family key exchange: CSIDH, CTIDH, dCSIDH or dCTIDH.

## Prerequisites

Know the construction, exact parameter set, source commit, public-key encoding and the protocol that authenticates the peers. The inspector needs Python 3.11+.

## Limitations

No CSIDH-family scheme is a NIST or IETF standard, and no implementation listed here is suitable for production on its own evidence. This skill covers defensive integration, not cryptanalysis. SIDH and SIKE are different, broken schemes.

## Warn first: highctidh is not security reviewed

[highctidh](https://codeberg.org/vula/highctidh) is the implementation most users will find. Its own [README](https://codeberg.org/vula/highctidh/raw/branch/main/src/README.md) opens with this notice:

> This is an unofficial fork of high-ctidh. This is highly experimental software and it has not yet been reviewed for security considerations. We encourage users of this software to assume that there are vulnerabilities until a review confirms otherwise.

Say this plainly in every answer that recommends, compares or integrates highctidh, and attribute it to upstream. "Not recommended for production" alone is not enough: the user should know the maintainers themselves tell people to assume vulnerabilities. Active releases, PyPI packages and a passing constant-time test do not change that notice. Check the README again in case a review has since been published.

If the user needs post-quantum key exchange in production, point them to standardized ML-KEM. It is not a drop-in replacement: a KEM needs a ciphertext from the peer, while CSIDH is non-interactive.

## Choose the artifact

| Artifact | Use it for |
|---|---|
| highctidh v1.0.2026101300 | Experiments with CTIDH in C, Python or Go |
| [dCTIDH](https://github.com/PaZeZeVaAt/dCTIDH) | Reproducing the dCTIDH paper; x86-64 with ADX only |
| [sina1777/CSIDH](https://github.com/sina1777/CSIDH) `SW/` | Comparing outputs with that repository's hardware design; **not constant-time** |
| Original CSIDH code | Proof of concept and history |

Details, sizes and traps are in [references/status-parameters.md](references/status-parameters.md). Read [references/implementation-security.md](references/implementation-security.md) before calling highctidh, changing action code, or making a timing or fault claim.

CSIDH and CTIDH keys are not interchangeable, even at the same size. A label such as "CSIDH-512" does not identify a prime, exponent bounds or encoding. Pin the source commit.

## Available Scripts

Finn code mode: if `run_script` lists `bash`, set `code` to `bash(command=...)` with the shell example and its required working directory. Otherwise use the CLI directly. Stop on denial.

From the skill package, list CSIDH-family code, pins and call sites in the target project. Findings are leads to inspect, not verdicts:

```bash
python3 scripts/inspect-project.py --root /path/to/target/project --json
```

## Checks that must not be skipped

1. **Validate every untrusted public key before the secret action.** Range and nonsingularity checks are not enough. The curve must be supersingular with the expected order, checked by the algorithm for that exact parameter set.
2. **Reject the base curve (`A = 0`) as a peer key.** It is a valid curve, but the action on it returns your own public key. An attacker who sends it knows the "shared secret". highctidh's Python and Go decoders reject all-zero keys; its C `csidh()` and `validate()` accept them.
3. **Check the result of the action.** highctidh's C `csidh()` returns `false` for an invalid key and fills the output with random bytes, so ignored failures look like normal secrets.
4. **Never use the raw output as a key.** Feed the canonical encoding into a KDF together with the protocol version, the construction and parameter set, both public keys in a fixed role order, and the transcript.
5. **Add authentication and key confirmation in the protocol.** The bare exchange has neither. Static keys also give no forward secrecy.

Use types that make the order hard to break:

```text
EncodedPublicKey -> decode -> DecodedCurve -> validate -> ValidatedPublicKey
ValidatedPublicKey + SecretExponent -> SharedCurve -> KDF(transcript) -> SessionKey
```

## Test before making a claim

- Both action orders agree, and agree with source vectors for the same commit.
- These are rejected: wrong length, `A >= p`, `A = ±2`, `A = 0`, an ordinary curve, a key from another parameter set, and trailing bytes.
- Swapped roles, a changed transcript or a changed parameter identifier produce a different session key.
- C, Python and Go bindings of highctidh share one core. Agreement between them is not independent interoperability.

Report correctness, timing behavior, fault resistance and security level separately. None implies another.

## Examples

- "Can we ship highctidh in our VPN?" Quote the upstream notice first. Then explain the missing standard and review, and suggest ML-KEM for production. Offer an isolated experiment if they still want CTIDH.
- "Python and Go derive different secrets from the same keys": Python `dh()` returns SHAKE256 of the shared curve, while Go `DeriveSecret()` returns the raw curve bytes. Apply one protocol KDF to the raw encoding on both sides.
