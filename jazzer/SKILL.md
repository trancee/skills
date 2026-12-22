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
  updatedBy: "github-copilot/gpt-6.2-sol"
  updatedAt: "2026-12-22T19:03:24+01:00"
---

# Jazzer

## Purpose

Integrate defensive coverage-guided JVM tests with a meaningful invariant and separate regression runs from new mutation campaigns.

## Prerequisites

Use a compatible full JDK and native Jazzer runtime on Linux x86_64/arm64, macOS 12+ x86_64/arm64, or Windows x86_64; JUnit integration needs Jupiter 5.9+. Pin the tool and dependencies (probe: Jazzer 0.30.0 and JDK 21). Resolve bundled resources from the activated package; no runtime JARs are bundled. The inventory helper needs Python 3.10+.

## Limitations

Jazzer's hooks are not a sandbox. Isolate filesystem, network and process effects, remove live secrets, and get authorization for elevated tests or disclosure. Use this workflow for defensive testing, not exploit development or reproduction. A bounded run cannot establish security; Java probes do not validate JNI paths, which need their own instrumented evidence.

## Step 1: Select the boundary and execution route

1. RECORD the application entry point, invariant/security property, target classes/methods, existing test/build conventions, OS/architecture, full JDK and Jazzer version. Distinguish a regression replay from a new coverage-guided campaign.
2. JUnit-capable JVM project -> READ [references/junit.md](references/junit.md) and integrate a pinned test-scoped `jazzer-junit` dependency. Standalone target/replay -> READ [references/standalone.md](references/standalone.md). Prefer existing JVM test infrastructure; do not move runtime fuzz dependencies into production.
3. READ [references/targets.md](references/targets.md) before defining inputs/oracles. Use raw bytes for a raw parser, `FuzzedDataProvider` for explicit consumption, or supported typed parameters for structured values. Keep expected rejection separate from assertions and unexpected failures.
4. Defensive hook/detector integration, JNI sanitizers, configuration or upstream builds -> READ [references/advanced.md](references/advanced.md) for the applicable integration branch.

DONE: the requested behavior is reached by a supported target with a meaningful oracle, bounded isolated workload, explicit tool/JDK pin and selected execution mode.

## Step 2: Integrate and prove the target executes

1. For a disposable JUnit probe, copy [assets/pom.xml](assets/pom.xml) and [assets/SortFuzzTest.java](assets/SortFuzzTest.java) using the directory layout in `references/junit.md`. For a standalone parser probe, copy [assets/Base64Target.java](assets/Base64Target.java) and use the compile/run recipe in `references/standalone.md`.
2. Adapt the target to actual application code, supported input types and state reset. JUnit's default `PER_TEST` lifecycle does not reset before each mutation; use deliberate reset or supported `PER_EXECUTION` where needed. Unsupported mutator types/null domains are design decisions, not reasons to blanket-ignore exceptions.
3. Create target-specific seed/corpus/finding destinations before running. Use real representative and edge inputs; typed corpus bytes require Jazzer serialization, not hand-authored text guessed from parameter names. Preserve binary files unchanged across source control and upgrades.
4. Run regression first. Then enable `JAZZER_FUZZ=1` for exactly one selected JUnit fuzz method, or invoke the standalone launcher with one target and explicit libFuzzer limits. Check test discovery, instrumentation logs, actual mutating executions and termination; skipped/cached/regression-only runs are not fuzz proof.

DONE: the selected target's instrumented code executes under mutation, accepted/rejected input paths and meaningful assertions work, and corpus/artifact output locations are known.

## Step 3: Run and diagnose a bounded campaign

1. Set duration/execution/input/resource bounds appropriate to the application and keep target/thread/global state deterministic. Persist the exact command, working directory, JDK/build/classpath, Jazzer config and initial seeds.
2. Inspect coverage/features and target paths, not only execution count or corpus size. Tighten instrumentation to relevant implementation packages when dependency exploration dominates, but retain the code required to test the invariant.
3. Use value profiling/dictionaries/typed value pools only for a justified input gate. Preserve API-valid and malformed domains rather than filtering away defects. Distinguish Jazzer double-dash options from libFuzzer single-dash options and JVM arguments.
4. On a finding, preserve stack, dedup token and any existing artifacts privately. Stop or snapshot the corpus before using the inventory helper to record provenance.
5. Triage timeouts/OOMs, sanitizer signals, uncaught exceptions and failed oracles separately. Do not disable hooks, ignore tokens or broaden catch clauses to make the campaign green.

DONE: the campaign's actual executed targets, budget/termination, coverage boundary and any findings are captured without hiding rejected signals.

## Step 4: Replay, fix and deliver

1. For a known non-exploit regression, replay the original input as the only positional file with the same target/config; use matching dependencies for an existing Java regression test. Verify the same functional failure, not merely a nonzero exit. Route suspected vulnerabilities to the project's private process; retain evidence without reproducing an exploit.
2. Reduce functional regression inputs separately from the preserved originals. Fix the root cause, replay the functional cases, and retain a deterministic consumer-visible regression at the correct public seam.
3. Run a fresh bounded campaign on the final target and fix. Verify relevant code was instrumented and state reset remains sound; a plain JUnit regression pass alone is not proof of new fuzzing.
4. COPY [assets/findings.md](assets/findings.md) or use its fields in a short report. State observation versus vulnerability/causal interpretation, input provenance, replay/fix evidence, coverage and unexercised platforms/integrations. Do not upload crashes or propose public disclosure without authorization.
5. Stop owned fuzz workers/query/debug sessions and remove disposable downloads/builds/probe outputs. Preserve user corpora and requested findings; do not commit generated runtime artifacts or unrelated changes.

## Available Scripts

Finn code mode: if `run_script` lists `bash`, set `code` to `bash(command=...)` with the shell example and its required working directory. Otherwise use the CLI directly. Stop on denial.

| Script | Command from the skill root | Result |
| --- | --- | --- |
| `scripts/inventory-corpus.py` | `python3 scripts/inventory-corpus.py /path/to/corpus` | Read-only JSON of paths, sizes and SHA-256 for a directory or one file. Exit 2 on unreadable, unsupported or symlink input. It does not decode entries, infer coverage or delete duplicates. |

## Examples

In the disposable Maven layout from `references/junit.md`, run the bounded sort probe:

```sh
JAZZER_FUZZ=1 mvn '-Dtest=example.SortFuzzTest#sortPreservesValues' test
```

The seed `[3, -1, 3, 0]` must sort to `[-1, 0, 3, 3]`: the probe checks nondecreasing order and multiplicity. Confirm mutation actually starts; the method caps fuzzing at 10 seconds or 10,000 executions.

## Troubleshooting

- Native launcher cannot find libjvm -> check full JDK JAVA_HOME and OS/architecture; inspect launcher diagnostics before reinstalling.
- Class/bytecode instrumentation failure -> match runtime/compiler/dependency versions and target classpath; keep instrumentation enabled rather than suppressing it.
- JUnit reports no fuzzing -> inspect selected method, environment forwarding, Jupiter discovery and Gradle caching; one JVM fuzzes one selected method.
- No structured mutator or ignored seed -> choose supported types/serialization and confirm startup seed execution; do not count warnings/skips as coverage.
- Crash not in expected resources -> inspect actual working-directory fallback and output logs; preserve binary artifacts before migrating them.
- Replay is flaky -> start each replay from the same fixture state. If the failure depends on earlier operations, encode that sequence in the replay input; changing the random seed alone leaves the state dependency unresolved.
- Detector fires on legitimate test infrastructure -> establish narrowly scoped, authorized resources with the release API; retain the security property and instrumented verification.
