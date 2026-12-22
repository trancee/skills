---
name: nist-cavp
description: "Finds and integrates NIST CAVP/ACVP vectors. Use for primitive and component regression, ACVP client interoperability and validation prep. Not for Wycheproof."
metadata:
  category: "cryptography"
  author: "Philipp Grosswiler"
  tags: "crypto-test-vectors"
  source: "https://csrc.nist.gov/projects/cryptographic-algorithm-validation-program/"
  sourceVersion: "CAVP page revision 2026-12-16; ACVP protocol 1.0; NIST-hosted draft-ietf-acvp-spec-01 (2026-12-16 build)"
  createdBy: "github-copilot/gpt-5.6-sol"
  createdAt: "2026-08-28T19:38:42+02:00"
  updatedBy: "github-copilot/gpt-6.2-sol"
  updatedAt: "2026-12-22T19:03:24+01:00"
---

# NIST CAVP/ACVP

## Purpose

Find authoritative published vectors, preserve provenance and validate the claimed primitive/component behavior through the actual API.

## Prerequisites

Require the exact implementation capability, mode/operation and algorithm revision, the matching published vector specification, and Python 3 for the legacy structural checker. For a live session require the approved environment, capabilities and lab prerequisites; keep session credentials out of commands and reports.

## Limitations

Offline vectors and Demo are functional evidence, not a certificate. Do not use the corpus for cryptanalysis or infer current support from a historical download. The legacy checker validates response-file structure, not cryptographic outputs or bit-level semantics.

## 1. Track

- static CAVP: deterministic offline legacy regression
- public ACVP examples: pinned offline regression for exact algorithm/mode/revision
- ACVTS: capability-matched vectors/client/validation prep
- Demo: practice only
- Production: certificate path only via accredited CST/17ACVT lab
- static/Demo success != certificate

## 2. Capability

RECORD exact algorithm, standard revision, mode/component operation, parameters, sizes, lengths, byte/bit orientation, test types, directions, implementation API.
Distinguish nearby operations (`GCM`/`GMAC`, `sigVer`/`sigGen`, full algorithm/component, `keyGen`/`encapDecap`). Define implemented capability before vector selection/registration.

## 3. Source

1. READ `references/algorithm-sources.md`.
2. Static: current landing page -> Test Vectors link; never guessed media URL.
3. Component: check Component Testing.
4. ACVP: protocol 1.0; supported index -> exact algorithm spec/revision/schema; exclude revisions marked no longer supported by ACVTS.
5. Formal path: include current prerequisite table.
6. Historical download availability != current approval/support.

## 4. Acquire

- static -> READ `references/legacy-vectors.md`; HTTPS; temp download; archive test; path/symlink safety; SHA-256; atomic rename; same checks nested archives
- preserve original + landing/direct URLs + UTC retrieval + digest + algorithm/revision/operation + members/README/governing doc
- public ACVP examples -> `references/algorithm-sources.md`; acquire same-pin prompt + expected results
- ACVTS exchange -> `references/acvp.md`; preserve envelope/IDs; secrets never repo/argv/chat/log

## Available Scripts

Finn code mode: if `run_script` lists `bash`, set `code` to `bash(command=...)` with the shell example and its required working directory. Otherwise use the CLI directly. Stop on denial.

From the skill directory, structurally screen a published legacy response file before feeding it to an operation adapter:

```bash
python3 scripts/check-rsp.py /path/to/pinned-vectors/example.rsp
```

Set `--require-field`, `--hex-field`, and `--allow-marker` only from the governing format. `--include-txt` also scans `.txt` files within directory inputs; do not apply it to unrelated prose.

## 5. Parse

1. READ bundled README + governing spec.
2. Legacy CAVS: ordered headers/fields/repeats/markers/cases/source lines, not INI. Resolve checker failures against the governing format.
3. ACVP JSON: classify bare sample vs protocol envelope; validate root, IDs, and exact algorithm schema. Kotlin artifact parsing -> `libacvp-json-kotlin`.
4. PRESERVE empty values, leading zeros, widths, repeats, bit lengths, case IDs. REJECT malformed hex, unknown revision/type, impossible length, missing required field, duplicate singleton, unsupported bit input.

## 6. Execute

Static:
- KAT/AFT/MMT: exact operation+group context
- MCT: exact recurrence; carry key/IV/state/message/output
- LDT: prescribed generator; stream input
- authenticated decrypt `FAIL`: reject; no plaintext
- signature `P`=>accept; `F`=>reject
- DRBG: exact prediction-resistance/reseed sequence
- randomized generation: only controlled entropy/nonce/private-state seam

ACVP:
1. Preserve every `vsId/tgId/tcId`; dispatch exact algorithm/revision/mode/group/`testType`; unknown=>FAIL CLOSED.
2. Emit spec-required response fields/array order; one response per `vsId`.
3. Offline -> compare against matching expected results locally by ID; no registration/submission.
4. ACVTS -> register implemented capabilities+prerequisites before fetching; submit and retrieve session disposition. Sample-only diagnostics never a Production dependency.

## 7. Coverage+report

- run every applicable positive/negative/direction/size/parameter/stateful group for each claimed capability
- unsupported groups explicit; no silent filtering
- fast subset allowed only with defined full-corpus job
- parser/API separated by narrow operation adapter
- failure: source, entry/vector set, group context, `COUNT` or IDs, operation, lengths, expected, actual, first divergent state
- OUT: copy `assets/integration-report.md`; exact provenance/coverage/prereqs/commands/outcomes/limits
- formal-validation claim only with qualifying Production lab work + listed certificate

## Troubleshooting

- ambiguous algorithm/revision => STOP selection
- direct URL absent from landing => historical
- unsafe archive path/symlink => reject extraction
- checker vs documented shape => read governing doc before parser change
- bit case vs byte API => unsupported OR verified bit adapter; never round
- MCT/DRBG divergence => compare first internal checkpoint
- unknown ACVP revision/type => update from its spec; never borrow another revision
- Production unavailable => complete offline/Demo; status=not validated
