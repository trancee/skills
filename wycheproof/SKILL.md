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
  updatedBy: "github-copilot/gpt-6.2-sol"
  updatedAt: "2026-12-22T19:03:24+01:00"
---

# Wycheproof

## Purpose

Select published Wycheproof vectors, validate the corpus, and assert published outcomes through the maintained public API and its parsers. Report verified cases and unsupported capabilities.

## Prerequisites

- Fix API/version, operation, parameters, encodings, sizes, and approved `acceptable` policy.
- Obtain vectors, declared schemas and transitive refs at one pin. Use a JSON Schema validator for subsets/packages or the pinned Go toolchain for full checkout format checks. Structural helper: Python 3 standard library.

## Limitations

- Functional checking only: unchanged published cases. For suspected vulnerabilities, retain evidence privately and coordinate with the affected maintainer; no exploitability investigation, vector mutation or publication.
- Helper checks structure only, not schema conformance or cryptographic results. A pass establishes scoped regression evidence, not security proof, NIST certification, a benchmark, or design guidance.

## Available Scripts

Finn code mode: if `run_script` lists `bash`, set `code` to `bash(command=...)` with the shell example and its required working directory. Otherwise use the CLI directly. Stop on denial.

Run from the skill package. Pass paths to the vectors and the matching schemas in the pinned corpus.

| Script | When to run | CLI |
| --- | --- | --- |
| [check-vectors.py](scripts/check-vectors.py) | Check the structure of vendored vector files or directories alongside schema validation. | `python3 scripts/check-vectors.py --schemas-dir /path/to/wycheproof/schemas /path/to/wycheproof/testvectors_v1` |

## Examples

For an unchanged published case and its declared schema, first validate the corpus. If a valid decryption case specifies empty plaintext, assert successful decryption and zero output bytes; success status alone would miss an adapter returning the wrong bytes.

## Step 1: Pin and select the corpus

Read [integration guidance](references/integration.md) before selecting or vendoring vectors; use it for established-vector integration only.

1. Pin the full `C2SP/wycheproof` commit in the submodule, vendor record, or versioned package. Do not fetch a moving default branch in CI.
2. Select by public operation, not just primitive: distinguish encrypt/decrypt, sign/verify, key generation/key validation, and encapsulation/decapsulation.
3. Use `testvectors_v1/` for the current format. Use the v0 tag only for explicit legacy support and do not mix loaders.
4. Record the commit, selected vectors, schemas, and update mechanism.

## Step 2: Validate before running tests

Read [vector format](references/vector-format.md) to find the schema and encoding rules. Use the schema declared by each vector, not a filename guess or potentially stale `doc/` guidance.

- Full checkout: run only the documented upstream format check and lint at the pinned revision; do not generate or rewrite vectors.
- Vendored subset or package: validate against the exact declared schema and transitive references, then run the bundled structural checker with `--schemas-dir`.
- Stop on duplicate JSON keys, missing or unknown schemas, count mismatches, duplicate or noncontiguous `tcId` values, unknown results, or undefined flags.

## Step 3: Run cases through the public API

- Separate generic JSON parsing from the operation/encoding adapter. Dispatch by declared schema and group `type`; reject unknown types rather than falling back to another adapter. Apply group parameters to each case.
- Preserve empty values, leading zeros, malformed ASN.1, signed integers, and unusual lengths as specified. Pass the original key, signature, or ciphertext encoding to the public parser without normalization.
- Distinguish a documented API rejection from a crash, timeout, resource error, unsupported group, or adapter failure.

## Step 4: Assert the published result

| Result | Required assertion |
| --- | --- |
| `valid` | Accept and match the exact expected output or behavior. |
| `invalid` | Reject as documented without releasing unauthorized plaintext, a key or shared secret, or a successful verification result. |
| `acceptable` | Resolve flags through root `notes` and apply the named project policy. Count acceptance and rejection separately; if accepted, assert the expected output and safety conditions. |

Use the operation and schema to interpret the result, not a case filename or flag alone. For example, when a `valid` case specifies a fallback output, assert that exact output rather than requiring an error.

## Step 5: Account for coverage

1. Run all applicable positive and negative groups for every claimed parameter, encoding, operation, and direction. List unsupported groups with the API limitation; do not silently filter them.
2. Use a fast subset only when CI also runs the full selected corpus.
3. Review added, removed, or reclassified cases and schema changes before adopting a new pinned corpus.

## Step 6: Record evidence

Use the [integration report](assets/integration-report.md) for the pin, files, schemas, API version, groups, policy, counts, and exact commands. Verify that every selected case was asserted or explicitly recorded as unsupported. For a mismatch, record the file, commit, schema, group type/source, `tcId`, result, flags, expected and observed behavior, and disposition. Flag notes describe the case; they do not prove root cause.

## Troubleshooting

| Symptom | Resolution |
| --- | --- |
| An old filename is absent | Select the current file by the algorithm and declared schema. |
| The schema is unknown or schema validation fails after a structural pass | Confirm vector/schema revisions and reference files. Update the loader or pin a supported corpus; never substitute a different schema. |
| The upstream check cannot import JSON v2 packages | Use the Go toolchain declared in the pinned checkout. |
| A test group has no adapter | Record it as unsupported and exclude its capability from coverage claims, not from the report. |
| An `acceptable` case has no project policy | Mark it unresolved; do not count it as a pass. |
| A result differs from the published expectation | Check revision, group parameters, adapter, and assertion against the unchanged case. If the suite observes acceptance or unauthorized output for an `invalid` case, record a failure even if the API later returns an error. Apply the private handling rule above if a vulnerability is suspected. |
