# Profiles, tasks and reports

Build-script values override annotations. `main` is the default profile.

```kotlin
benchmark {
    configurations {
        named("main") {
            warmups = 10
            iterations = 10
            iterationTime = 1
            iterationTimeUnit = "s"
        }
        register("smoke") {
            include(".*CriticalBenchmark.*")
            warmups = 0
            iterations = 1
            iterationTime = 100
            iterationTimeUnit = "ms"
        }
    }
}
```

- `mode` is `thrpt` or `avgt`. `reportFormat` is `json` (default), `csv`, `scsv` or `text`.
- `include` and `exclude` are regular expressions on the fully qualified benchmark name.
- `param("size", "10", "1000")` sets a public mutable `@Param` property; values are strings.
- `threads` (0.6.0+) has an effect only on JVM and Native.

## Tasks

For target `jvm` and profile `smoke`:

| Task | Runs |
| --- | --- |
| `benchmark` | `main` profile, all targets |
| `jvmBenchmark` | `main` profile, one target |
| `smokeBenchmark` | `smoke` profile, all targets |
| `jvmSmokeBenchmark` | `smoke` profile, one target |
| `jvmBenchmarkJar` | builds a self-contained JMH JAR in `build/benchmarks/jvm/jars/` |

Use the JAR for JMH options and profilers: `java -jar <jar> -h`. Before 0.6.0, this task failed with the configuration cache enabled.

## Advanced options

| Option | Values and default |
| --- | --- |
| `advanced("jvmForks", n)` | default `1`; `0` runs in the same process; `"definedByJmh"` uses `@Fork`, or 5 forks without it |
| `advanced("jmhIgnoreLock", true)` | sets the `jmh.ignoreLock` property |
| `advanced("nativeFork", ...)` | `"perBenchmark"` (default) or `"perIteration"` |
| `advanced("nativeGCAfterIteration", ...)` | default `false` |
| `advanced("jsUseBridge", ...)` | default `true`; prevents inlining on JS and Wasm |

Source: [configuration options at 0.6.0](https://github.com/Kotlin/kotlinx-benchmark/blob/v0.6.0/docs/configuration-options.md).
