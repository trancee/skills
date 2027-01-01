---
name: libacvp-json-kotlin
description: "Maps libacvp and ACVP JSON to Kotlin. Use for envelopes, bundles, session or registration artifacts, vectors and responses. Not for ACVP session operation or legacy CAVP."
compatibility: "libacvp v2.3.3; ACVP protocol 1.0. Algorithm revisions are separate dispatch keys. Kotlin examples use kotlinx.serialization JSON; inspector requires Python 3.11+."
metadata:
  category: "cryptography"
  author: "Philipp Grosswiler"
  tags: "crypto-test-vectors"
  source: "https://github.com/cisco/libacvp"
  sourceVersion: "cisco/libacvp v2.3.3 @ 349511978d064473c27c0a34ce69946da4e44ab1; ACVP protocol 1.0"
  createdBy: "github-copilot/gpt-5.6-sol"
  createdAt: "2026-09-05T19:01:40+02:00"
  updatedBy: "github-copilot/claude-opus-5.6"
  updatedAt: "2027-01-01T16:06:30+01:00"
---

# libacvp JSON in Kotlin

## Purpose

Read and write ACVP prompts, responses and libacvp offline files in Kotlin without losing IDs, lengths or secrets.

## Prerequisites

Have sample files, and know which tool and version wrote them and whether each is a prompt, a response or a registration. Kotlin code uses kotlinx.serialization JSON. The inspector needs Python 3.11+.

## Limitations

A file that parses is not proof of a correct algorithm or a validation. Use `nist-cavp` to choose vectors and run sessions, and `kotlinx-serialization` for general serializer questions.

## Available Scripts

Finn code mode: if `run_script` lists `bash`, set `code` to `bash(command=...)` with the shell example and its required working directory. Otherwise use the CLI directly. Stop on denial.

From the skill package, summarize only the selected artifact's structure under the approved redaction policy:

```bash
python3 scripts/inspect-acvp-json.py path/to/file.json --json
```

It prints field names, types and counts, never values. It reports duplicate JSON keys, wrong roots, and missing or repeated IDs. Use it before writing models, and do not paste raw files into logs or chats: offline files contain a live token.

## Start from the template

Copy [assets/AcvpEnvelope.kt](assets/AcvpEnvelope.kt) and change its package. It compiled with Kotlin 2.4.10 and kotlinx.serialization 1.13.0, and accepted four NIST prompt files. It tells three shapes apart:

| Root | Meaning |
|---|---|
| Array starting with `{"acvVersion": ...}` | Protocol message |
| Array starting with `url`, `jwt`, `vectorSetUrls` | libacvp offline file |
| Object with `vsId`, `algorithm`, `testGroups` | One bare vector set, as NIST publishes them |

[references/file-shapes.md](references/file-shapes.md) shows each shape, the registration format and an ordering rule for response files. Read it before writing any file that libacvp will upload.

## Decode from the outside in

A test case does not say what it is. Its meaning depends on `algorithm`, `mode` and `revision` in the vector set and on `testType`, `direction` or `parameterSet` in the group. So a polymorphic serializer on the case class cannot work.

1. Decode the vector-set header and keep groups as `JsonObject`.
2. Choose a codec by the exact `(algorithm, mode, revision)`.
3. Let that codec read the group header, then choose the case type.
4. Stop on an unknown value. Do not fall back to a neighboring revision.

Use separate classes for prompt and response cases. Otherwise keys and other inputs get copied into the response. Revision changes in libacvp 2.3.x and field examples are in [references/algorithm-dispatch.md](references/algorithm-dispatch.md).

## Traps

- **`isSample` appears in vector sets too,** not only in session metadata. A strict header class without it fails on every NIST prompt file with `Encountered an unknown key 'isSample'`. A classifier that treats `isSample` as session metadata drops the first vector set.
- **`revision` can be missing.** NIST's AES-GCM-SIV and DSA KeyGen prompts have none. Map that case explicitly.
- **Lengths count bits.** A 989-bit message has 124 bytes of hex, with the last partial byte left-aligned. Do not require `hex.length * 4 == len`.
- **kotlinx.serialization silently keeps the last duplicate key,** also in `parseToJsonElement`. Check for duplicates with the inspector or a streaming parser first.
- **Its exceptions quote the input.** Messages end with `JSON input: ...`, which can put keys or tokens in logs. Catch `SerializationException` and report only the path and field name.
- **`val x: String?` without a default is required.** Add `= null` only if the field is optional. Missing, `null`, `""` and `0` have different meanings in ACVP.
- **Keep hex as `String` in the models.** `BigInteger` loses leading zeros. Use `Long` for IDs and lengths; LDT lengths exceed `Int`.
- **Keep `ignoreUnknownKeys = false`** for algorithm data. An unknown field often means a new revision that your code would compute wrongly.
- **Data classes print their fields.** Wrap a `jwt`, private key or seed in a type with a redacted `toString`.

## Write responses

Copy `vsId`, `tgId` and `tcId` from the prompt, and send only the fields that the response schema lists.

- MCT returns `resultsArray`, in iteration order.
- A failed authenticated decryption returns `"testPassed": false` and no plaintext field.
- Compare with expected files as JSON trees: object order is irrelevant, array order matters.

## Test

Use a current NIST prompt for each supported algorithm and revision, plus one real offline file with the token replaced. Test a duplicate key, a repeated `tcId`, an unknown revision, an odd hex length, and a zero-length message. Assert that a marker value used as `jwt` or private key never appears in an error or log. A round trip through your own models proves little, because a wrong model can read what it wrote.

Many files under libacvp's `test/json` are old or broken on purpose. Some say `acvVersion: 0.5`. Use them only together with the unit test that loads them.

## Example

To add ML-DSA signing: take `ML-DSA-sigGen-FIPS204-tr1` from NIST's fixtures, run the inspector, register a codec for `("ML-DSA", "sigGen", "FIPS204-tr1")`, and give seed-format and expanded private keys separate types, selected by the group's `keyFormat`.
