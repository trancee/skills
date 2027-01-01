---
name: kotlin-coroutines
description: "Use for Kotlin coroutines: scope/dispatchers, cancellation/failure, Flow, channels, shared state, virtual-time tests or hang/leak diagnosis. Not for raw threads or Reactive Streams without coroutines."
compatibility: "Current kotlinx.coroutines 1.11.0 is built with Kotlin 2.2.20 and supports JVM, JS/Wasm web, and Native variants as published. Platform integrations require matching modules. Helper requires Python 3.11+ and defusedxml; run with uv."
metadata:
  category: "kotlin-multiplatform"
  author: "Philipp Grosswiler"
  tags: "concurrency"
  source: "https://kotlinlang.org/docs/coroutines-guide.html"
  sourceVersion: "kotlinx.coroutines 1.11.0@8564f65764d3d05893cec026c6e94250e2b23874"
  createdBy: "github-copilot/gpt-5.6-sol"
  createdAt: "2026-08-30T15:00:36+02:00"
  updatedBy: "github-copilot/claude-opus-5.6"
  updatedAt: "2027-01-01T16:01:45+01:00"
---

# Kotlin coroutines

## Purpose

Version changes and easily missed traps in kotlinx.coroutines. General structured-concurrency, Flow and channel guidance is in the [official guide](https://kotlinlang.org/docs/coroutines-guide.html).

## Prerequisites

Keep every `kotlinx-coroutines-*` module on one version; mixed versions cause linkage errors. Check the resolved version, not just the declared one.

## Limitations

The inspector finds candidate risks by text, not proof. A passing virtual-time test does not cover real dispatchers, blocking code or a minified build.

## Changes in 1.11.0

From the [release notes](https://github.com/Kotlin/kotlinx.coroutines/releases/tag/1.11.0):

- **Passing a `Job` to `launch`, `async` and similar is deprecated.** It replaces the parent, so the child is no longer cancelled or awaited with its scope. Use the right scope instead. Hiding the job in `context + Job()` silences the warning but keeps the bug.
- `CoroutineDispatcher` as a context key is deprecated. Read `context[ContinuationInterceptor]`.
- Legacy `kotlinx-coroutines-test` builders moved further through deprecation. Use `runTest` and scheduler-based dispatchers.
- Promise APIs moved to the shared `web` source set, and on Wasm/JS they accept only `JsAny` subtypes.
- On JS and Wasm/JS, exceptions that cannot propagate are now reported to the JS runtime instead of only logged. They can fail a page or a Node process that used to continue.
- `StateFlow.collectLatest` returns `Nothing`, so code after it is reported as unreachable.
- New: `ReceiveChannel.consumeTo`, `SharedFlow.asFlow`, `CompletableDeferred.asDeferred` and a `StateFlow.onSubscription` that returns a `StateFlow`. `suspendCancellableCoroutine` and `runBlocking` have `callsInPlace` contracts.
- Fixed, so suspect these on older versions: cancelling an RxJava worker from `asScheduler` left work running; `flowOn` with a `ThreadContextElement`; simultaneous cancellation of a SharedFlow emitter and subscriber; `shareIn`/`stateIn` stopping early in R8-optimized builds; an internal failure when the uncaught exception handler itself throws.

It is built with Kotlin 2.2.20, which is not a minimum for consumers.

## Traps

- `catch (e: Exception)` and `runCatching` around suspending calls swallow `CancellationException`. Rethrow it before mapping errors or retrying.
- `withTimeout` can fire after the block has acquired a resource but before it returns, which leaks it. Store the resource in a variable outside the block and close it in `finally`.
- `async(start = LAZY)` awaited one at a time runs sequentially. Call `start()` on all of them first.
- `consumeEach` cancels the whole channel when one consumer fails. With several consumers, use `for (x in channel)`.
- `select` favours the first ready clause, so a busy channel can starve later ones. A closed channel is always ready; use `onReceiveCatching`.
- `CoroutineExceptionHandler` does nothing on a child coroutine or `async`.
- `Dispatchers.IO` on Native is an extension: import `kotlinx.coroutines.IO`. It does not exist on JS or Wasm.
- Desktop JVM has no `Dispatchers.Main` without `kotlinx-coroutines-swing` or `-javafx`.

## Tests

- `runTest` has a 60-second real-time limit. A timeout usually means a coroutine that never ends or work on a real dispatcher, not a limit that is too short. Put endless collectors in `backgroundScope`.
- `Dispatchers.IO` and `Default` ignore virtual time. Inject dispatchers that share `testScheduler`.
- `advanceTimeBy(d)` does not run tasks scheduled exactly at `d`. Call `runCurrent()` after it.
- On JS, return the `runTest` result from the test function, or the test passes before it has run.

Example, a 300 ms search debounce: submit `cat`, advance 299 ms, submit `cats`, advance 300 ms, then call `runCurrent()`. Expect one request, for `cats`. Without `runCurrent()` there is none.

## Available Scripts

Finn code mode: if `run_script` lists `bash`, set `code` to `bash(command=...)` with the shell example and its required working directory. Otherwise use the CLI directly. Stop on denial.

Run from the skill package; `--root` points to the target repository.

| Script | When to run | Command |
| --- | --- | --- |
| `scripts/inspect-project.py` | Find dependency/dispatcher setup and candidate ownership, cancellation, and test-scheduler risks. | `uv run --script scripts/inspect-project.py --root path/to/target-project --json` |
