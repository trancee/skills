# Lincheck testing strategies

Sources: [Testing strategies](https://kotlinlang.org/docs/lincheck-testing-strategies.html) and [options](https://kotlinlang.org/docs/lincheck-testing-strategies-options.html).

## Model checking

Controls scheduling by instrumenting shared-memory and synchronization points. Produces reproducible detailed traces and minimizes failures. On 4.0, select `LincheckSettings.MemoryModel.RelaxedJava` for memory-order risks such as unsafe publication or store buffering; older model checking and 4.0's sequentially consistent mode miss such behaviors. Relaxed Java mode enables dynamic partial-order reduction automatically; in sequentially consistent mode, opt in with `modelChecking { partialOrderReduction = true }`. Model coverage is not full JVM behavior.

## Stress

Runs scenarios repeatedly under OS/JVM scheduling. Faster, no sequential-consistency simulation assumption, can expose real memory-model/library behavior, but failures are probabilistic and reports lack exact execution traces.

Use both for load-bearing primitives when model-check determinism and stress realism cover different risks.

## Scenario options

4.0 defaults: `scenarioGeneration {}` uses `randomScenarios = 100`, `invocationsPerScenario = 10_000`, `threads = 2`, and `operationsBefore`/`operationsPerThread`/`operationsAfter` = 5/5/5. `LincheckSettings.invocationTimeoutMs` defaults to 30,000. `modelChecking { loopDetection {} }` defaults to loop bound 50, recursion bound 20, and 10 loop iterations before a thread switch (keep the switch threshold below the loop bound).

Start defaults. Constrain arguments first; then tune the dimension matching the bug. Excess threads/actors can explode state space and reduce useful depth.

Failed-scenario minimization removes irrelevant actors. Disable only temporarily to inspect context.

4.0's `modelChecking { analyzeStdLib = true }` default analyzes standard-library concurrent collections. `addGuarantee(...treatAsAtomic|ignore)` can reduce instrumentation. Each guarantee is a trusted assumption: scope predicates narrowly and verify they cannot hide subject behavior.
