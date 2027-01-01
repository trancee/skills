# Concurrent data-structure tests

Source: [How to test data structures](https://kotlinlang.org/docs/lincheck-how-to-test-data-structures.html).

```kotlin
class StackTest {
    private val stack = ConcurrentStack<Int>()

    @Operation
    fun push(value: Int) = stack.push(value)

    @Operation
    fun pop(): Int? = stack.pop()

    @Test
    fun checkSchedules() = Lincheck.runConcurrentTest(LincheckSettings { modelChecking() }, this::class)
}
```

Without settings, the class form runs the **stress** strategy. Lincheck generates initial, parallel and post operations and checks the results for linearizability.

## Operations

Expose every public concurrent method and return its real result; expected exceptions are results too. The options of `@Operation` change which histories are valid, so set them only if the production contract says so:

- `nonParallelGroup`: operations of one group never overlap
- `runOnce`: at most once per invocation
- `blocking`: blocking is intended; on other operations it hides a progress bug
- `cancellableOnSuspension`: may be cancelled while suspended
- `promptCancellation`: cancellation can win after the resume

## Arguments

Use `@Param` with a small range so that operations collide: repeated keys, empty and full capacity, boundaries. Wide random ranges hide races.

## Custom scenarios

`scenarioGeneration { addCustomScenario { ... } }` with `initial`, `parallel`/`thread` and `post` keeps a known failing history. Keep random scenarios as well.

## Verification

- By default the tested class itself, run sequentially, defines the correct results. If its sequential behavior can also be wrong, set `scenarioGeneration { sequentialSpecification = Reference::class.java }` with the same operation names and signatures.
- `LinearizabilityVerifier` is the default. `SerializabilityVerifier` ignores real-time order, and `QuiescentConsistencyVerifier` relaxes marked operations. Use a weaker verifier only if the public contract is weaker; otherwise it accepts bugs.
- `@Validate` on a function without arguments checks the final state, for example size accounting or links. Throw when it is invalid.

## Progress

`modelChecking { checkObstructionFreedom = true }` checks obstruction freedom only. A failure also disproves lock freedom and wait freedom; a pass proves neither.

Sources: [results](https://kotlinlang.org/docs/lincheck-results-validation.html), [progress](https://kotlinlang.org/docs/lincheck-progress-guarantees.html).
