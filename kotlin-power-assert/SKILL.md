---
name: kotlin-power-assert
description: "Instruments Kotlin assertions. Use for Power-assert Gradle/Maven setup, KMP selection, missing diagrams, runtime intrinsics, @PowerAssert, soft assertions, and CallExplanation. Not for test design."
compatibility: "Gradle or Maven with compiler, Power-assert plugin, and runtime on one Kotlin version. The inspector uses uv, Python 3.11+, and inline defusedxml dependencies."
metadata:
  category: "testing-quality"
  author: "Philipp Grosswiler"
  tags: "test-design"
  source: "https://kotlinlang.org/docs/power-assert.html"
  sourceVersion: "Kotlin 2.4.21@9180ce6a7a7d3627f88b424717583f28ddca052d (2026-10-08)"
  createdBy: "github-copilot/gpt-5.6-sol"
  createdAt: "2026-08-30T17:43:53+02:00"
  updatedBy: "github-copilot/gpt-6.2-sol"
  updatedAt: "2026-12-22T19:03:24+01:00"
---

# Kotlin Power-assert

## Purpose

Select transformed assertion calls, diagnose value diagrams, or publish Power-assert-aware APIs/renderers. Route build/toolchain work to `kotlin-gradle`, test behavior to `kotlin-development`, and target hierarchy to `kotlin-multiplatform`. Assertion-library choice without Power-assert, compiler-plugin development, and non-Kotlin assertions are out of scope.

## Prerequisites

Identify the Kotlin version owner, modules and compilations that compile the call sites, assertion overloads, runtime dependencies, and any library consumers. Before adoption or upgrade, read the [Power-assert guide](https://kotlinlang.org/docs/power-assert.html), [stability status](https://kotlinlang.org/docs/components-stability.html), and release notes. Obtain explicit acceptance before relying on Experimental APIs in production/library code.

## Limitations

Selection is by callable name, not overload signature; verify each used overload. Precomputed Booleans hide inner values, and transformation does not enable assertions at runtime. Published assertions must still behave intentionally for consumers without call-site transformation.

## Step 1: Define the diagnostic contract

State which calls should transform and the expected failure type, message, and diagram. Preserve the test framework, assertion semantics, source-set hierarchy, and version owner unless the request changes them.

## Step 2: Inspect current integration

Use the [inspector](#scripts) to locate Gradle/Maven application, plugin versions, compile selectors, runtime dependencies, annotated APIs, and explanation consumers. Confirm whether each call site is compiled with the plugin, including production sources only when intended.

Completion: static configuration and every relevant call site are mapped to the compilation that compiles it.

## Step 3: Apply the compiler plugin

READ `references/setup-gradle-maven.md`.

1. APPLY `kotlin("plugin.power-assert")` or `org.jetbrains.kotlin.plugin.power-assert` to each module compiling transformed call sites.
2. ALIGN its version exactly with the module's Kotlin compiler/plugin version; keep one version owner.
3. KEEP the default selection of all test source sets for test-only diagnostics.
4. ENABLE main/custom source sets only when their assertion diagnostics are required and runtime/deployment impact is accepted.
5. USE the Maven compiler plugin plus `kotlin-maven-power-assert` dependency for Maven builds.

Completion: the plugin artifact loads on each intended compilation with one aligned Kotlin version.

## Step 4: Select functions and compilations

READ `references/configuration.md`.

1. KEEP `kotlin.assert` as the default unless another assertion function is used.
2. ADD exact fully-qualified callable names through `functions`; configuration is a set, not an overload signature matcher.
3. OMIT `@PowerAssert`-annotated functions from `functions`; the annotation makes calls discoverable when the caller's compilation has the plugin.
4. ON Kotlin 2.4.21, use `compilationFilter` (`PowerAssertCompilationFilter.TESTS`/`ALL` or a predicate over `KotlinCompilation`). Remove deprecated nonempty `includedSourceSets`: it overrides the filter; empty/default sets leave the filter effective.
5. CONFIRM every configured function has a supported Boolean condition plus final `String`/message-lambda shape before relying on transformation.

Completion: each intended call is selected once and each unintended compilation remains untransformed.

## Step 5: Write diagnostic assertions

1. KEEP the causal expression inside the transformed call; precomputed Boolean variables hide their subexpressions.
2. USE stable values and side-effect-free predicates so captured intermediate values explain one evaluation clearly.
3. RETAIN meaningful custom messages; Power-assert appends expression context rather than replacing domain intent.
4. USE `require`/`check` when a precondition or invariant must be enforced unconditionally, rather than relying on `kotlin.assert`.
5. VERIFY null, short-circuit, property getter, collection, string, and multiline rendering cases relevant to the assertion.

Example: temporarily put this in a test compiled with `kotlin.test.assertTrue` selected:

```kotlin
val items = listOf("red", "blue")
kotlin.test.assertTrue(items.size == 3, "Expected three items")
```

Expect an assertion failure retaining the custom message and showing `items.size` as `2`. A failure with only the message does not demonstrate call-site transformation.

Completion: a deliberate failure shows the failing expression and the values needed to identify its cause without changing assertion semantics.

## Step 6: Author Power-assert-capable APIs

READ `references/library-integration.md`.

1. APPLY the compiler plugin to the library module and retain/add its runtime dependency.
2. OPT IN narrowly to `ExperimentalPowerAssert`, MARK the assertion function with `@PowerAssert`, and mark message/builders or sensitive/noisy parameters/types with `@PowerAssert.Ignore`.
3. ACCESS `PowerAssert.explanation` only inside an annotated function.
4. HANDLE a nullable explanation and preserve the library's existing failure type, contracts, soft-collection behavior, and message policy.
5. TEST both a plugin-enabled consumer and the documented non-transformed fallback path.

Completion: published annotation/runtime metadata lets enabled consumers transform calls while library behavior remains intentional without call transformation.

## Step 7: Implement soft assertions or custom rendering

1. COLLECT failures instead of throwing inside the soft scope, then throw one aggregate failure after the block.
2. READ `CallExplanation.arguments` in parameter order; handle `null` for implicit/default/ignored arguments.
3. SLICE source with `startOffset` inclusive and `endOffset` exclusive.
4. USE `toDefaultMessage()` unless a stable custom renderer is required; custom renderers must tolerate new expression shapes across Experimental upgrades.
5. REGISTER unannotated collector functions or annotate owned ones, then verify multiple failures appear in deterministic order.

Completion: all expected failures and expression diagrams appear once in one aggregate result.

## Step 8: Verify and report

1. COMPILE every transformed target/compilation.
2. RUN one deliberate failing assertion using the owning test task (for example `./gradlew :library:test --tests 'example.DiagnosticTest'` for JVM, or `./mvnw -Dtest=DiagnosticTest test` with Maven Surefire). Capture exception type, custom message, source expression, and intermediate values.
3. RUN normal tests after removing/reversing the deliberate failure.
4. VERIFY plugin-disabled/fallback behavior for published assertion APIs.
5. COPY `assets/power-assert-report.md`; fill versions, configuration, functions, compilations, failure evidence, runtime API, and Experimental limitations.

## Scripts

Finn code mode: if `run_script` lists `bash`, set `code` to `bash(command=...)` with the shell example and its required working directory. Otherwise use the CLI directly. Stop on denial.

Run from the skill package; `--root` points to the target repository.

| Script | When to run | Command |
| --- | --- | --- |
| `scripts/inspect-project.py` | Locate Power-assert plugin, runtime, and compilation selection before edits. | `uv run --script scripts/inspect-project.py --root path/to/target-project --json` |

## Troubleshooting

Read `references/troubleshooting.md`. Reproduce with one failing assertion in the caller's owning compilation, not just the assertion library. Fix the first configuration/runtime failure rather than reconstructing diagrams by hand; re-run the failure, then restore and run the affected tests.

- Plugin ID unresolved -> align repositories/plugin management and use the Kotlin plugin's exact version.
- No value diagram -> inspect caller module, source-set/compilation selection, exact fully-qualified function name, supported shape, and expression structure.
- `NotImplementedError` from `PowerAssert.explanation` -> apply/align the plugin where the annotated function is compiled and verify the runtime dependency; never call the intrinsic from an unannotated function.
- Gradle Experimental warning -> add the narrow documented `ExperimentalKotlinGradlePluginApi` opt-in around the DSL after accepting stability; do not suppress all compiler warnings.
- Gradle selector unresolved -> use the version's `compilationFilter` API; match compilation names (`main`/`test`), not source-set names. Remove nonempty deprecated `includedSourceSets` overrides; verify every intended target.
- JVM `assert` does not fail -> enable assertions for that runtime/test task or use `require`/`check` when enforcement must be unconditional.
- Maven transforms nothing -> configure both `<compilerPlugins><plugin>power-assert</plugin>` and the matching `kotlin-maven-power-assert` plugin dependency.
- Library consumer fails at runtime -> test plugin-enabled and fallback consumers; align `kotlin-power-assert-runtime` with the compiler plugin.
