# Settings and migration

## Defaults in 4.0

| Setting | Default |
| --- | --- |
| strategy in `LincheckSettings` | stress |
| `modelChecking.memoryModel` | `SequentialConsistency` |
| `scenarioGeneration.randomScenarios` | 100 |
| `scenarioGeneration.invocationsPerScenario` | 10,000 |
| `scenarioGeneration.threads` | 2 |
| `operationsBefore` / `operationsPerThread` / `operationsAfter` | 5 / 5 / 5 |
| `invocationTimeoutMs` | 30,000 |
| `modelChecking.loopDetection` | loop bound 50, recursion bound 20, thread switch after 10 loop iterations |
| `modelChecking.analyzeStdLib` | `true` |

- Keep the thread-switch threshold below the loop bound.
- Lambda tests reject non-default `scenarioGeneration` values.
- More threads and operations make the state space explode. Restrict argument values first.
- The relaxed Java memory model turns on partial-order reduction. For the sequentially consistent model, set `modelChecking { partialOrderReduction = true }`.
- `addGuarantee(... treatAsAtomic | ignore)` reduces the work, but it is an assumption that can hide the bug. Match only code you trust.

## Migrate 3.x to 4.0

Artifact and packages stay the same.

| 3.x | 4.0 |
| --- | --- |
| `ModelCheckingOptions().check(...)` | `Lincheck.runConcurrentTest(LincheckSettings { modelChecking { } }, this::class)` |
| `StressOptions().check(...)` | `Lincheck.runConcurrentTest(LincheckSettings { stress() }, this::class)` |
| Scenario counts, threads, custom scenarios, verifier options | inside `scenarioGeneration { }` |
| Invocation timeout | `invocationTimeoutMs` |

Defaults can differ, so compare the explicit values. Run earlier failing scenarios again. Source: [4.0 release](https://github.com/JetBrains/lincheck/releases/tag/lincheck-4.0).

## Migrate 2.x to 3.0

- Artifact: `org.jetbrains.kotlinx:lincheck` is now `org.jetbrains.lincheck:lincheck`.
- Package: `org.jetbrains.kotlinx.lincheck` is now `org.jetbrains.lincheck`.
- `Lincheck.runConcurrentTest` for arbitrary code is new.

Defaults read from [`LincheckSettings.kt` at 4.0](https://github.com/JetBrains/lincheck/blob/lincheck-4.0/lincheck/src/jvm/main/org/jetbrains/lincheck/LincheckSettings.kt).
