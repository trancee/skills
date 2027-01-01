---
name: nist-cavp
description: "Finds and integrates NIST CAVP/ACVP vectors. Use for primitive and component regression, ACVP client interoperability and validation prep. Not for Wycheproof."
metadata:
  category: "cryptography"
  author: "Philipp Grosswiler"
  tags: "crypto-test-vectors"
  source: "https://csrc.nist.gov/projects/cryptographic-algorithm-validation-program/"
  sourceVersion: "CAVP page revision 2026-12-16; ACVP protocol 1.0; NIST-hosted draft-ietf-acvp-spec-01 (2026-12-16 build); usnistgov/ACVP-Server v1.1.0.44 and @3adf0837732eab0f801b387692b2db2166687208"
  createdBy: "github-copilot/gpt-5.6-sol"
  createdAt: "2026-08-28T19:38:42+02:00"
  updatedBy: "github-copilot/claude-opus-5.6"
  updatedAt: "2027-01-01T16:05:13+01:00"
---

# NIST CAVP/ACVP

## Purpose

Find the right published NIST vectors, run them through the real API, and state correctly what a pass means.

## Prerequisites

Know the exact algorithm, mode, operation and standard revision your code implements. The legacy file checker needs Python 3. A live ACVTS session also needs approved credentials; keep them out of commands, logs and reports.

## Limitations

Passing vectors is regression evidence, not a certificate. Only testing on the Production server through an accredited lab leads to one. The bundled checker reads file structure only; it does not compute anything.

## Choose the source

| Need | Use |
|---|---|
| Regression tests for a current algorithm | Public ACVP fixtures in `usnistgov/ACVP-Server`, without a session |
| Old `.rsp` files, or a mode with no ACVP fixture | Static CAVP archives, [references/legacy-vectors.md](references/legacy-vectors.md) |
| Practice with the live protocol | ACVTS Demo, [references/acvp.md](references/acvp.md) |
| A certificate | ACVTS Production through an accredited lab |

Links, the fixture pin and the list of withdrawn revisions are in [references/algorithm-sources.md](references/algorithm-sources.md). Use `wycheproof` for malformed-input cases and `libacvp-json-kotlin` for Kotlin models.

## Use public ACVP fixtures

Take all files from the same directory and commit:

- `prompt.json` holds the inputs. `expectedResults.json` holds the answers.
- `registration.json` describes capabilities. `internalProjection.json` is the server's own view. Neither is client input.
- Match answers by `vsId`, `tgId` and `tcId`, not by position alone.

Traps in the data, confirmed in the pinned fixtures:

- **Lengths are in bits and often not a multiple of 8.** SHA3-256 2.0 includes messages of 989 and 60 bits. A byte-only API cannot run them. Report them as unsupported; never round.
- **Partial bytes are left-aligned.** A 1-bit message of `1` is `"80"`.
- **A zero-length message is `""` in ACVP but usually `00` in legacy files,** with `Len = 0`. Use the length, not the hex.
- **Group fields apply to every case** in the group. Some prompts, such as AES-GCM-SIV, have no `revision` field.
- **Test types differ in procedure.** `AFT` is one call. `MCT` is an exact iteration that carries state between steps and returns `resultsArray`. `LDT` gives a pattern and a length of up to gigabytes; stream it.
- **Authenticated decryption** cases may expect failure. Then return `testPassed: false` and no plaintext.
- **Some ML-KEM decapsulation keys deliberately fail** the pairwise consistency check. NIST clarified this on 2026-12-16. Do not discard those cases as broken.

Dispatch on the exact algorithm, mode, revision and `testType`, and stop on an unknown value. Do not reuse the schema of another revision.

## Available Scripts

Finn code mode: if `run_script` lists `bash`, set `code` to `bash(command=...)` with the shell example and its required working directory. Otherwise use the CLI directly. Stop on denial.

From the skill directory, structurally screen a published legacy response file before feeding it to an operation adapter:

```bash
python3 scripts/check-rsp.py /path/to/pinned-vectors/example.rsp
```

Set `--require-field`, `--hex-field`, and `--allow-marker` only from the governing format. `--include-txt` also scans `.txt` files within directory inputs; do not apply it to unrelated prose.

## Report the result

State the source commit or archive digest, the algorithm, mode and revision, the number of cases run, and every group that was skipped with the reason. Keep these claims apart:

- "Passes the published vectors": regression evidence.
- "Passed on ACVTS Demo": practice. Demo also serves algorithms and revisions that are not on Production.
- "CAVP validated": only with a listed certificate for that implementation and operating environment.

For a mismatch, give the IDs or `COUNT`, the lengths, and the first wrong intermediate value. In MCT and DRBG tests, compare the first iteration before the last.

## Example

"Test our SHA3-256 against NIST": use `SHA3-256-2.0`, because revision 1.0 is withdrawn from ACVTS. Run the cases whose `len` is a multiple of 8, run the MCT group with its specified recurrence, and report how many bit-length cases the byte API could not run.
