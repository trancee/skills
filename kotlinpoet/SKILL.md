---
name: kotlinpoet
description: "Use for KotlinPoet source emission: specs, code blocks, imports/types, KSP output, metadata stubs and deterministic compile tests. Not for source rewriting, JavaPoet or KSP lifecycle."
compatibility: "KotlinPoet 2.5.0 was built with Kotlin 2.5.0 and KSP 2.3.15; these are not universal consumer minima. Core publishes JVM, JS, and WasmJS variants; kotlinpoet-ksp and kotlinpoet-metadata remain JVM-specific. Compile generated code with the consumer's language/API settings. Inspector requires Python 3.11+."
metadata:
  category: "kotlin-multiplatform"
  author: "Philipp Grosswiler"
  tags: "kotlin-codegen"
  source: "https://square.github.io/kotlinpoet/"
  sourceVersion: "square/kotlinpoet 2.5.0@794a139ed5a3a62d992c80d6ad8785d87efe76d4"
  createdBy: "github-copilot/gpt-5.6-sol"
  createdAt: "2026-09-10T19:10:35+02:00"
  updatedBy: "github-copilot/claude-opus-5.6"
  updatedAt: "2027-01-01T16:01:45+01:00"
---

# KotlinPoet

## Purpose

Emit Kotlin source with KotlinPoet safely and reproducibly. Use `ksp` for processor setup, rounds and incremental behaviour.

## Prerequisites

Keep `kotlinpoet`, `kotlinpoet-ksp` and `kotlinpoet-metadata` on one version. Core runs on JVM, JS and WasmJS; the KSP and metadata modules are JVM-only. Maven, or any build that ignores Gradle metadata, must depend on `kotlinpoet-jvm`.

## Limitations

- KotlinPoet writes new files; it does not parse or rewrite existing ones.
- It does not check that the output compiles. Compile generated code with the consumer's language version and explicit-API setting, and call it from a real consumer.
- Metadata interop produces stubs: signatures only, with no bodies, comments or source-only annotations. They are not evidence of binary compatibility.

## Traps

- **`%L` inserts text unescaped.** Passing external text to it is code injection. Use `%S` for strings, `%N` for names and `%T` or `%M` for symbols. `%L` is safe for a `CodeBlock`, a spec or a number.
- `%S` escapes `$`; `%P` keeps it as a live string template. Use `%P` only for templates the generator owns.
- Use one argument style per call: relative (`%S`), positional (`%1S`) or named (`%value:S` with `addNamed`, lowercase-first names). They cannot be mixed.
- **Line wrapping:** since 2.0, ordinary spaces never wrap. Put `♢` in the format string where a break is allowed.
- `ClassName.bestGuess()` infers nesting from capital letters and guesses wrong for unusual names. Build `ClassName(package, simpleNames)` from the real symbol.
- A primary-constructor property needs both a constructor `ParameterSpec` and a `PropertySpec` of the same name whose initializer is that parameter. Otherwise you get a separate property in the body.
- Sort symbols before building specs. Discovery order is not stable and makes output differ between machines.
- Use `NameAllocator` for names taken from external input, with tags based on identity rather than position. `addAliasedImport` resolves clashing simple names.

Example, a label with quotes and a dollar sign, plus a merged constructor property:

```kotlin
val name = ParameterSpec.builder("name", STRING).build()
val type = TypeSpec.classBuilder("Widget")
    .primaryConstructor(FunSpec.constructorBuilder().addParameter(name).build())
    .addProperty(PropertySpec.builder("name", STRING).initializer("%N", name).build())
    .addFunction(
        FunSpec.builder("label").returns(STRING)
            .addStatement("return %S", "say \"hi\" for \$5")
            .build()
    )
    .build()
```

Compile the output and check that `label()` returns exactly `say "hi" for $5`. Comparing source text alone would not catch `%P` used by mistake.

## With KSP

- Use `toClassName()` and `toTypeName(resolver)`, not `toString()` or parsed qualified names.
- Before 2.4.0, `KSType.toTypeName()` without a resolver throws on type parameters. For a generic function in a generic class, chain them: `ksFunction.typeParameters.toTypeParameterResolver(ksClass.typeParameters.toTypeParameterResolver())`.
- Call `addOriginatingKSFile` for each source that contributes, then `fileSpec.writeTo(codeGenerator, aggregating = …)`. Writing with `File` bypasses KSP's cleanup and leaves stale output. `aggregating` follows what can change the file, not how many files you write.

## Output changes by version

Expect golden files to change when crossing these releases.

- **[2.3.0](https://github.com/square/kotlinpoet/releases/tag/2.3.0):** KDoc escapes `/*` and `*/`. On older versions, escape `*/` in external text yourself, or it can close the comment and inject code. The `:interop:javapoet` module is no longer published. Type aliases can be nested in types.
- **[2.4.0](https://github.com/square/kotlinpoet/releases/tag/2.4.0):** annotation arrays use `[]` instead of `arrayOf`, and `toAnnotationSpec` no longer special-cases varargs. Context parameters come after annotations. `get` and `set` lose their backticks. Wrapped file comments keep `//`. Recursive bounds such as `Enum<E : Enum<E>>` no longer overflow. New: explicit backing fields, multi-field value classes and `addComment()`.
- **[2.5.0](https://github.com/square/kotlinpoet/releases/tag/2.5.0):** carriage returns and a trailing newline in `%S` and `%P` arguments are preserved. Triple quotes in `%P` and keyword context-parameter names are escaped. KSP type-use annotations are kept. An infinite loop on clashing import aliases is fixed. Context receivers are deprecated. New: companion blocks and extensions, which the consumer's compiler must support, and `addThrowsKdoc()`.

## Available Scripts

Finn code mode: if `run_script` lists `bash`, set `code` to `bash(command=...)` with the shell example and its required working directory. Otherwise use the CLI directly. Stop on denial.

Run from the skill package; `--root` points to the target repository. Use `--strict` only when warnings should fail the invocation (exit 1; inspection errors exit 2).

| Script | When to run | Command |
| --- | --- | --- |
| `scripts/inspect-project.py` | Find builder/format, origin tracking, determinism, and compile-test risks before reviewing the generator. | `python3 scripts/inspect-project.py --root path/to/target-project --json` |
