---
name: jazzer
description: "Integrates Jazzer JVM fuzzing. Use for JUnit or standalone targets, structured mutation, corpus triage, or defensive JNI sanitizer testing. Don't use for Jazzer.js or device instrumentation."
compatibility: "Requires a compatible full JDK and Jazzer native runtime: upstream supports Linux x86_64/arm64, macOS 12+ x86_64/arm64, Windows x86_64. JUnit integration requires Jupiter 5.9+. Smoke baseline: Jazzer 0.30.0, JDK 21. Corpus inventory: Python 3.10+, stdlib only."
metadata:
  category: "testing-quality"
  author: "Philipp Grosswiler"
  tags: "runtime-safety"
  source: "https://github.com/CodeIntelligenceTesting/jazzer"
  sourceVersion: "v0.30.0 @ dd9416b74d263b56fc848cd782b061baf5f962a6; docs accessed 2026-11-08"
  createdBy: "github-copilot/gpt-6.1-sol"
  createdAt: "2026-11-08T14:19:29+01:00"
  updatedBy: "github-copilot/claude-opus-5.6"
  updatedAt: "2027-01-01T16:08:12+01:00"
---

# Jazzer

## Purpose

Add coverage-guided fuzz tests to JVM code, run them for a limited time, and triage, replay and keep the findings.

## Prerequisites

A full JDK (not only a JRE) on Linux x86_64/arm64, macOS 12+ or Windows x86_64. JUnit integration needs Jupiter 5.9+. The bundled probes were tested with Jazzer 0.30.0 and JDK 21.

## Limitations

Jazzer hooks are **not a sandbox**. Fuzzed code can still write files, start processes and use the network, so run it in an isolated workspace without real secrets. Use this skill for defensive testing only, not for exploit development. Fuzzing Java code says nothing about JNI code, which needs its own instrumentation.

## Choose the setup

- Project with JUnit: read [JUnit](references/junit.md) and add `jazzer-junit` in test scope.
- Standalone target or replay of a file: read [standalone](references/standalone.md).
- Input types, invariants and lifecycle: read [targets](references/targets.md).
- Options, security detectors, JNI sanitizers or building Jazzer: read [advanced](references/advanced.md).

## Traps

- Without `JAZZER_FUZZ=1`, a `@FuzzTest` only replays saved inputs. A green run is then a regression test, not fuzzing.
- Fuzzing mode runs **one** fuzz method per JVM and skips the others. Select the method explicitly.
- Gradle can skip a fuzz run as up to date. Use `--rerun-tasks`.
- The default lifecycle does not call `@BeforeEach` between mutations. Reset state in the method or use `Lifecycle.PER_EXECUTION`.
- Corpus files for typed parameters are in Jazzer's own format. Hand-written text or JSON is not read as you expect.
- Saved findings go to the test resources only if the `<Class>Inputs/<method>` directory exists. Otherwise look in the working directory.
- Catch only the documented exception for invalid input, and only around the call that can throw it. A broad `catch` hides real defects.

## Example

Set up the disposable Maven probe described in [JUnit](references/junit.md) from [pom.xml](assets/pom.xml) and [SortFuzzTest.java](assets/SortFuzzTest.java), then fuzz one method:

```sh
JAZZER_FUZZ=1 mvn '-Dtest=example.SortFuzzTest#sortPreservesValues' test
```

It stops after 10 seconds or 10,000 executions. Check the log for executed mutations and for instrumentation of your own packages.

## Handle a finding

1. Save the input file, stack trace, `DEDUP_TOKEN`, command, Jazzer version and classpath before you change anything.
2. Replay that file alone with the same target and check that the **same** failure occurs, not just a nonzero exit code.
3. Handle suspected vulnerabilities through the project's private process. Do not upload crash inputs.
4. Fix the cause, replay the original input, add it as a regression input, and fuzz again for a limited time.

Do not disable hooks, ignore tokens or widen a `catch` to make a run pass. A run without findings is not proof of correctness or security.

## Available Scripts

Finn code mode: if `run_script` lists `bash`, set `code` to `bash(command=...)` with the shell example and its required working directory. Otherwise use the CLI directly. Stop on denial.

| Script | Command from the skill root | Result |
| --- | --- | --- |
| `scripts/inventory-corpus.py` | `python3 scripts/inventory-corpus.py /path/to/corpus` | Read-only JSON of paths, sizes and SHA-256 for a directory or one file. Exit 2 on unreadable, unsupported or symlink input. It does not decode entries, infer coverage or delete duplicates. |

## Troubleshooting

- Launcher cannot find libjvm: `JAVA_HOME` must point to a full JDK with the right architecture.
- Instrumentation fails on a class: its bytecode is too new for this Jazzer version. Compile with a lower `--release`; do not turn instrumentation off.
- JUnit discovery fails, for example with a missing `TempDirFactory`: Jazzer 0.30.0 brings JUnit 5.9 artifacts. Align all JUnit modules with the JUnit BOM.
- No mutator for a type: use a supported type, or build the object from `FuzzedDataProvider`.
- Replay is not reproducible: state from earlier runs matters. Put the operation sequence into the input.
- A detector reports intended access to a test resource: allow that resource with `BugDetectors` in a limited scope instead of disabling the detector.
