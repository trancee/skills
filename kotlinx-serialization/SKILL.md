---
name: kotlinx-serialization
description: "Use for kotlinx.serialization plugin and @Serializable, JSON/KMP formats, custom/contextual serializers, polymorphism, schema evolution or decode failures. Not for ORM or Java Serializable."
compatibility: "Matching Kotlin compiler and serialization plugin, plus a compatible independently versioned runtime/format. The inspector uses uv, Python 3.11+, and inline defusedxml dependencies."
metadata:
  category: "kotlin-multiplatform"
  author: "Philipp Grosswiler"
  tags: "kotlin-serialization"
  source: "https://kotlinlang.org/docs/serialization.html"
  sourceVersion: "kotlinx.serialization v1.13.0; v1.12.0@4c28c3e33c145da536f1f4a671f70e5eb5b62b9c; Kotlin v2.5.0@9e595e8c8769c928d75875e38cf9daa27f10105e"
  createdBy: "github-copilot/gpt-5.6-sol"
  createdAt: "2026-08-30T15:10:58+02:00"
  updatedBy: "github-copilot/claude-opus-5.6"
  updatedAt: "2027-01-01T16:01:45+01:00"
---

# kotlinx.serialization

## Purpose

Version changes and wire-format traps in kotlinx.serialization. For basic setup and API usage, use the [official docs](https://kotlinlang.org/docs/serialization.html).

## Prerequisites

The compiler plugin (`kotlin("plugin.serialization")`, or `kotlin-maven-serialization` in Maven) must match the Kotlin version. The runtime is versioned separately: 1.13.0 is based on Kotlin 2.4.10 and works with the 2.5.0 plugin. Do not upgrade Kotlin only to update the runtime.

## Limitations

- JSON is the only stable format. CBOR, ProtoBuf, Properties, HOCON (JVM only) and custom encoder APIs are experimental.
- A round trip through one version of your code does not test compatibility. Keep payloads written by each supported version.

## Version changes

**Skip 1.12.0 and go to 1.13.0.** 1.12.0 wrapped exceptions thrown by custom serializers and constructors in `JsonException`. [1.13.0](https://github.com/Kotlin/kotlinx.serialization/releases/tag/v1.13.0) reverted that, and upstream recommends skipping 1.12.0. On 1.13.0, an `IllegalArgumentException` from a model's `init` block reaches the caller as itself, so catching only `JsonException` misses it.

Since [1.12.0](https://github.com/Kotlin/kotlinx.serialization/releases/tag/v1.12.0):

- JSON decoding limits nesting depth and throws `JsonDecodingException` beyond it. Deep but valid payloads can start failing; set the experimental `maxNestingDepth`.
- `JsonNamingStrategy`, `@KeepGeneratedSerializer`, `@SerialInfo`, `ContextualSerializer` and `listDescriptor` and similar builders are stable. `JsonException`, `exceptionsWithDebugInfo` and `maxNestingDepth` still need `@OptIn(ExperimentalSerializationApi::class)`.
- `ChunkedDecoder` is deprecated.
- CBOR writes unsigned types as positive integers, which changes stored bytes, and `CborLabel` decoding is fixed.
- ProtoBuf schema generation is fixed for value classes and `oneof` defaults. `ProtoUnknownFieldHolder` keeps unknown fields so that an older relay can pass them on.

## Traps

- A nullable property without a default is still required. Write `val x: String? = null` to accept a missing key.
- A default does not cover an explicit `null` on a non-null property. That needs `coerceInputValues`, which also hides unknown enum values.
- **The discriminator disappears** when a value is encoded through its subtype. `Json.encodeToString(dog)` with static type `Dog` writes no `type`; encode it as `Animal`.
- Without `@SerialName`, a subtype's wire name is its qualified class name, so moving or renaming the class breaks stored data.
- A property with the same serial name as the class discriminator fails at runtime. Rename one of them.
- Getter-only and delegated properties are silently left out.
- ProtoBuf: never reuse or renumber `@ProtoNumber`. An empty list is encoded as nothing, so give lists a default of `emptyList()`.
- `exceptionsWithDebugInfo = false` keeps input out of the library's own messages, not out of exceptions your serializers throw.
- **Android release builds only:** the bundled R8 rules do not cover serializable classes with a *named* companion object. Add the [documented keep rules](https://github.com/Kotlin/kotlinx.serialization#android) and test a minified build.

## Changing a schema

Test both directions: old reader with new payload, and new reader with old payload. A new field with a default covers only the second.

```kotlin
@Serializable
data class Profile(@SerialName("name") val displayName: String, val locale: String = "en")

check(Json.decodeFromString<Profile>("""{"name":"Ada"}""") == Profile("Ada", "en"))
```

The property was renamed safely because the key stayed `name`. A deployed reader without `locale` still rejects `{"name":"Ada","locale":"fr"}` unless it sets `ignoreUnknownKeys = true`, so release that setting first.

## Available Scripts

Finn code mode: if `run_script` lists `bash`, set `code` to `bash(command=...)` with the shell example and its required working directory. Otherwise use the CLI directly. Stop on denial.

Run from the skill package; `--root` points to the target repository.

| Script | When to run | Command |
| --- | --- | --- |
| `scripts/inspect-project.py` | Find serializer plugin/runtime setup and candidate wire call sites before diagnosis or migration. | `uv run --script scripts/inspect-project.py --root path/to/target-project --json` |
