---
name: kotlinx-benchmark
description: "Runs kotlinx-benchmark. Use for JVM/JS/Native/Wasm targets, profiles, JMH JARs, JSON comparisons, and runner failures. Not for production profiling, AndroidX benchmarks, or standalone JMH."
compatibility: "kotlinx-benchmark 0.6.0 requires Kotlin 2.2.0+; upstream recommends the latest Gradle 8 release or newer. Its experimental Wasm support is guaranteed only for Kotlin 2.2.0. The plugin and runtime must match. Native benchmarks execute only on the host. Helper requires Python 3.11+."
metadata:
  category: "testing-quality"
  author: "Philipp Grosswiler"
  tags: "performance-measurement"
  source: "https://github.com/Kotlin/kotlinx-benchmark"
  sourceVersion: "kotlinx-benchmark v0.6.0@05c7b7769786e2888cfa2e2c146a321e0be92004 (2026-12-19)"
  createdBy: "github-copilot/gpt-5.6-sol"
  createdAt: "2026-08-30T14:34:58+02:00"
  updatedBy: "github-copilot/claude-opus-5.6"
  updatedAt: "2027-01-01T16:06:46+01:00"
---

# kotlinx-benchmark

## Purpose

Set up, run or diagnose kotlinx-benchmark for Kotlin/JVM, Java, JS, Native or Wasm, and compare its reports. It is not for production profiling, AndroidX Benchmark, standalone JMH or load testing.

## Prerequisites

Kotlin 2.2.0+ and the latest Gradle 8 release or newer. The plugin and runtime versions must be identical. Know which targets can run on the current host.

## Limitations

The library is Alpha and its Wasm support is experimental. Native benchmarks run only on the host target. A smoke run proves that benchmarks execute; it says nothing about performance.

## Version differences

- **0.6.0** (2026-12-19) adds multithreaded benchmarks on JVM and Native: `@Threads` on the class, or `threads` in a profile. JS and Wasm ignore both settings and use one thread. All threads share the same state.
- 0.6.0 hides most plugin and runtime declarations that were public before, so build logic that used them can stop compiling.
- 0.6.0 fixes the benchmark JAR task with the configuration cache, CSV reports on Windows, and engine parameters on JS and Wasm.
- **0.5.0** replaced the generator based on the compiler API with KSP. This removed the Kotlin 2.5 linkage errors seen with 0.4.x.
- Wasm is guaranteed only with Kotlin 2.2.0 for both 0.5.0 and 0.6.0.

Source: [release notes](https://github.com/Kotlin/kotlinx-benchmark/releases/tag/v0.6.0).

## Available Scripts

Finn code mode: if `run_script` lists `bash`, set `code` to `bash(command=...)` with the shell example and its required working directory. Otherwise use the CLI directly. Stop on denial.

Run from the skill package; pass the target project as `--root`.

| Script | When to run | Command |
| --- | --- | --- |
| [inspect-project.py](scripts/inspect-project.py) | Inventory declared target/profile pairs and plugin/runtime settings before edits. | `python3 scripts/inspect-project.py --root /path/to/target-project --json` |

## Set up and run

1. Register the targets with [target setup](references/setup-targets.md).
2. Add a short `smoke` profile with [profiles and tasks](references/profiles-tasks.md).
3. Run one target and profile. The task name is `<target><Profile>Benchmark`:

   ```bash
   ./gradlew :benchmarks:jvmSmokeBenchmark
   ```

4. Check the number of benchmarks, the parameters and the units in the report before you start a long run.

## Write a benchmark

```kotlin
@State(Scope.Benchmark)
open class ParseBenchmark {
    @Param("10", "1000")
    var size = 0

    private lateinit var input: String

    @Setup
    fun prepare() {
        input = List(size) { it }.joinToString(",")
    }

    @Benchmark
    fun parse(): List<Int> = input.split(",").map(String::toInt)
}
```

- Common code supports only `Scope.Benchmark`, and `@State` is required. Other scopes and `Level` values are JVM-only.
- A benchmark method takes no argument or one `Blackhole`. Return the result, or consume several with the `Blackhole`.
- A `Blackhole` does not stop constant folding or loop hoisting. Read inputs from mutable state.

## Compare results

- Build first, then alternate baseline and candidate on the same host, toolchain and profile. Record both commits and keep the raw JSON.
- Compare only entries with the same benchmark, parameters, mode and unit. Higher is better for `thrpt`; lower is better for `avgt`.
- Shared CI runners are too noisy for strict limits. Use them for smoke runs and measure on dedicated machines.
- Changing Kotlin, JDK, JMH or the plugin needs a new baseline. Do not report it as a code change.

## Troubleshooting

- No benchmark found: check that the registered name is the target or source-set name, that the runtime is in that source set, and that `include` matches the full name.
- JVM generation fails on a final class: add the all-open plugin for `org.openjdk.jmh.annotations.State`.
- Native task missing: the target is not the host target.
- Result is zero or too fast: the work was removed or the input is constant.
