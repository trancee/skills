---
name: wycheproof
description: "Integrates published Wycheproof vectors. Use when selecting a corpus, validating schemas, or checking crypto API regression tests. Do not use for vector generation or cryptanalysis."
compatibility: "Bundled structural checker uses Python 3. For vendored vectors, also use a JSON Schema validator; for a full checkout, use the Go toolchain declared by the pinned revision."
metadata:
  category: "cryptography"
  author: "Philipp Grosswiler"
  tags: "crypto-test-vectors"
  source: "https://github.com/C2SP/wycheproof"
  sourceVersion: "C2SP/wycheproof@cb2308fa39a7451e03405ef4796d62dc9924d82d"
  createdBy: "github-copilot/gpt-5.6-sol"
  createdAt: "2026-08-28T19:26:56+02:00"
  updatedBy: "github-copilot/claude-opus-5.6"
  updatedAt: "2027-01-01T16:05:13+01:00"
---

# Wycheproof

## Purpose

Run published Wycheproof vectors against a cryptographic API and assert the right outcome for each case.

## Prerequisites

Know the API, its operations, parameters and encodings. Get vectors and schemas from one commit. The bundled checker needs Python 3; a full upstream check needs Go 1.27+.

## Limitations

Functional tests with unchanged published cases only. A pass is not a security proof or a NIST validation. The bundled checker reads structure; it does not validate against the JSON Schema or compute anything.

## Get the vectors

- Pin a full commit of [C2SP/wycheproof](https://github.com/C2SP/wycheproof). The v1 format has no release tags, and results are sometimes reclassified.
- Use `testvectors_v1/`. The old `testvectors/` directory was removed; its last state is the tag `wycheproof-v0-vectors`. The two formats need different loaders.
- If you vendor a subset, copy each file's declared schema from `schemas/` and every schema it references.
- Choose files by operation, not only by algorithm. Encrypt and decrypt, sign and verify, and key generation and decapsulation are separate coverage.

Field encodings and the upstream check are in [references/vector-format.md](references/vector-format.md).

## Assert each result

| Result | What your test must check |
|---|---|
| `valid` | The call succeeds **and** the output is exactly as expected |
| `invalid` | The call rejects with its documented error and releases no plaintext, key or success flag |
| `acceptable` | Either may be fine. Look up each flag in the file's `notes`, decide on a policy and count both outcomes. If accepted, the output must still match |

Traps:

- **`valid` can describe a modified ciphertext.** ML-KEM cases flagged `MalleableCiphertext` are `valid`: decapsulation must use implicit rejection and return the exact expected `K`. Throwing an error is a failure. They were added at commit `3fa63dd0344a`.
- **Do not skip `acceptable` cases** or count them as passes by default. They mark legacy behavior and weak parameters that need a decision.
- **A crash, timeout or adapter error is not a rejection.** Only the documented error counts for `invalid`.
- **Pass raw bytes to the public parser.** Re-encoding a key or DER signature in the adapter removes the defect that the case tests.
- **An empty expected output is still an output.** Check that decryption returned zero bytes, not only that it succeeded.
- **Read group fields first.** Keys, sizes and curves usually sit in the group, not in the case.

Dispatch by the declared `schema` and the group's `type`. Report a type without an adapter as unsupported. Silent filtering is the most common way to claim coverage that does not exist.

## Available Scripts

Finn code mode: if `run_script` lists `bash`, set `code` to `bash(command=...)` with the shell example and its required working directory. Otherwise use the CLI directly. Stop on denial.

Run from the skill package. Pass paths to the vectors and the matching schemas in the pinned corpus.

| Script | When to run | CLI |
| --- | --- | --- |
| [check-vectors.py](scripts/check-vectors.py) | Check the structure of vendored vector files or directories alongside schema validation. | `python3 scripts/check-vectors.py --schemas-dir /path/to/wycheproof/schemas /path/to/wycheproof/testvectors_v1` |

It reports duplicate JSON keys, missing schemas, wrong counts, duplicate or non-contiguous `tcId` values, unknown results and undefined flags.

## Update the corpus

Compare the old and new corpus with the **same** library version first. New failures then come from new or reclassified cases, not from your code. Review changed `acceptable` cases against the policy before moving the pin.

## Report

Give the commit, files, library version, and counts for valid, invalid, acceptable-accepted, acceptable-rejected and unsupported cases. For a mismatch add the file, `tcId`, group type, flags, and expected and observed behavior. A flag describes the case; it does not prove the cause of a failure.

If the library accepts an `invalid` case, treat it as a possible vulnerability. Report it privately to the maintainer before publishing.

## Example

A Java AES-GCM wrapper returns `null` when the tag is wrong. For `invalid` cases, assert the documented `null` and that no plaintext buffer was written. For `valid` cases with an empty `msg`, assert an empty array, so that `null` cannot pass.
