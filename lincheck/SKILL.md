---
name: lincheck
description: "Tests JVM concurrency with Lincheck. Use for interleavings, linearizability, model checking, stress, races, deadlocks, or obstruction freedom. Not for benchmarks or non-JVM tests."
compatibility: "Lincheck 4.0 uses org.jetbrains.lincheck:lincheck and LincheckSettings for lambda and data-structure tests. Lincheck executes only on JVM; use JVM or Android host-test source sets in KMP. Helper requires Python 3.11+ and defusedxml; run with uv."
metadata:
  category: "testing-quality"
  author: "Philipp Grosswiler"
  tags: "concurrency"
  source: "https://kotlinlang.org/docs/lincheck-guide.html"
  sourceVersion: "Lincheck 4.0@0c6982dbd1fe1ae481992c57e188385e5c6dd5e0"
  createdBy: "github-copilot/gpt-5.6-sol"
  createdAt: "2026-08-30T15:18:42+02:00"
  updatedBy: "github-copilot/claude-opus-5.6"
  updatedAt: "2027-01-01T16:06:46+01:00"
---

# Lincheck

## Purpose

Find concurrency bugs on the JVM by exploring thread interleavings of arbitrary code or generated operations on a data structure. Use `kotlin-coroutines` for coroutine and Flow design and `kotlinx-benchmark` for performance.

## Prerequisites

Lincheck 4.0 (`org.jetbrains.lincheck:lincheck:4.0`) as a test dependency in a JVM or Android host-test source set. Check the [guide](https://kotlinlang.org/docs/lincheck-guide.html) and [releases](https://github.com/JetBrains/lincheck/releases/latest) before you change the version.

## Limitations

Lincheck runs only on the JVM. In KMP, put it in `jvmTest` or the Android host tests, never in `commonTest`. A pass means that no counterexample was found within the configured bounds and memory model; it is not a proof.

## Available Scripts

Finn code mode: if `run_script` lists `bash`, set `code` to `bash(command=...)` with the shell example and its required working directory. Otherwise use the CLI directly. Stop on denial.

Run from the skill package; pass the target project as `--root`.

| Script | When to run | Command |
| --- | --- | --- |
| [inspect-project.py](scripts/inspect-project.py) | Locate declared dependencies, API generation, operation metadata, and strategy settings before migration or diagnosis. | `uv run --script scripts/inspect-project.py --root /path/to/target-project --json` |

## Choose the API

Both forms use `Lincheck.runConcurrentTest` in 4.0. Test the exact choreography of threads, such as lock order or check-then-act, with a lambda:

```kotlin
@Test
fun counter() = Lincheck.runConcurrentTest {
    var counter = 0
    val first = thread { counter++ }
    val second = thread { counter++ }
    first.join()
    second.join()
    assertEquals(2, counter)
}
```

This test fails and shows the lost update. Create all state and threads inside the block and join the threads there. Do not add timeouts or sleeps for a deadlock; Lincheck reports the stall itself.

Test a concurrent data structure with a class of `@Operation` functions; read [data structures](references/data-structures.md). Read [settings and migration](references/settings-migration.md) for options, defaults and moving from 2.x or 3.x. In a project pinned to an older version, keep its old API.

## Choose the strategy and memory model

- **Model checking** controls the schedule. It gives a reproducible trace, so start with it.
- **Stress** uses the real JVM scheduler. Its failures are random and have no trace.
- **The default strategy depends on the overload.** A lambda without settings uses model checking. A test class, or any `LincheckSettings` that does not select a strategy, uses stress. Call `modelChecking()` explicitly when you need a trace.
- Model checking is sequentially consistent by default and **misses memory-order bugs** such as unsafe publication or a missing `volatile`. In 4.0, select the relaxed model:

```kotlin
Lincheck.runConcurrentTest(memoryModel = MemoryModel.RelaxedJava) { /* ... */ }
```

Before 4.0, use stress tests for these bugs. For important lock-free code, run both strategies.

## Fix a failure

Run the test against the broken code first and keep the reported scenario. Follow the trace to the first wrong read or write, and fix the production code rather than bounds, guarantees or the verifier. Then run the same scenario again:

```bash
./gradlew :collections:jvmTest --tests 'example.ConcurrentMapTest'
```

Keep a custom scenario if random generation could stop finding the bug.

## Troubleshooting

- Test passes although the code is broken: use fewer distinct argument values, return the real results from operations, add a custom scenario, or select the relaxed memory model.
- False stall: check for real blocking or spinning, then adjust `blocking`, the loop bound or the timeout for that case only.
- Suspended operation never finishes: set `cancellableOnSuspension` only if production code supports cancellation.
- Bug disappears after adding logs: logs change the schedule. Use the trace or the Lincheck IntelliJ plugin.
- Warnings about dynamic agents or field offsets: some code may not be instrumented, so check Lincheck and JDK compatibility before you trust a pass.
