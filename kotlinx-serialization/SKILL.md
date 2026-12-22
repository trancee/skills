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
  updatedBy: "github-copilot/gpt-6.2-sol"
  updatedAt: "2026-12-22T19:03:24+01:00"
---

# kotlinx.serialization

## Purpose

Configure serializer generation and format policy, design or evolve wire models, and diagnose missing serializers or decoding failures. Route build-only work to `kotlin-gradle`, target design to `kotlin-multiplatform`, and API lookup to `kotlin-api-reference`. Java `Serializable`, Android Parcelize, reflection-only mappers, ORM, protocol-schema compiler design, and models without a wire boundary are out of scope.

## Prerequisites

Identify the exact format and relevant payload/schema, producer/consumer versions, supported Kotlin targets, compatibility directions, trust/privacy boundaries, model ownership, and persistence/transport lifetime. Runtime 1.13.0 is based on Kotlin 2.4.10; verify the selected compiler/runtime pair rather than matching their version numbers.

## Limitations

JSON is stable; bundled non-JSON formats are Experimental, and HOCON is JVM-only. Serialization does not preserve object identity or reference cycles. A round-trip can hide symmetric schema drift; verify compatibility against independently produced or historical payloads.

## Step 1: Establish the wire contract

READ the [serialization guide](https://kotlinlang.org/docs/serialization.html), version-matched format/API pages, and [release notes](https://github.com/Kotlin/kotlinx.serialization/releases/latest) before version or wire changes. Treat serialized names, discriminator values, field numbers, defaults, nullability, requiredness, and custom descriptor shape as wire schema.

## Step 2: Inspect configuration and serialization sites

Use the [inspector](#available-scripts) to locate compiler/runtime versions and scopes, target declarations, format options, serializers, and shrinker risks. Treat text matches as candidates; inspect the actual enclosing model and format instance before drawing conclusions.

Completion: every changed encoder/decoder and model maps to one effective format instance and dependency set.

## Step 3: Configure compiler plugin and runtime

READ `references/setup-platforms.md`.

1. MATCH `org.jetbrains.kotlin.plugin.serialization` exactly to the Kotlin compiler plugin version.
2. SELECT the independently versioned runtime format artifact, normally `kotlinx-serialization-json`; keep all serialization runtime modules aligned.
3. ADD the format dependency to the narrowest owning source set; use base coordinates in common KMP source sets.
4. APPLY format-specific platform/experimental limits and Android shrinker rules.
5. VERIFY generated `.serializer()` access by compiling an annotated model and performing one encode/decode.

Completion: compiler-generated serializer and selected format work on every intended platform.

## Step 4: Model the serialized shape

READ `references/models-evolution.md`.

1. ANNOTATE only data intended for serialization; referenced custom types also need serializers.
2. RECORD each backing-field property name/type/nullability/default/required policy. Getter-only and delegated properties are not serialized by default.
3. USE stable `@SerialName` values for externally persisted fields/types and polymorphic discriminators; preserve them across source renames.
4. EXCLUDE derived/secret/transient state intentionally with `@Transient` plus a valid default where required.
5. VERIFY generic type serializers and descriptors with concrete type arguments.

Completion: descriptor and golden payload express the intended wire schema exactly.

## Step 5: Configure format behavior

For JSON, READ `references/json.md`. For CBOR, ProtoBuf, Properties, HOCON, or custom formats, READ `references/formats-security.md`.

1. CREATE one policy-specific format instance rather than scattered defaults/options.
2. DECIDE unknown-key, default, explicit-null, leniency, special-number, map-key, naming, discriminator, module, nesting-depth, and exception-debug behavior. In 1.13.0, do not assume arbitrary serializer/constructor exceptions are wrapped in `JsonException`; 1.12.0's broad wrapping was reverted.
3. KEEP strict parsing at untrusted boundaries unless compatibility explicitly requires relaxation.
4. BOUND input size/depth/resource use outside the serializer where the format offers no adequate limit.
5. NEVER log exception/input text containing secrets; use privacy-safe exception configuration and sanitization.

Completion: every format option has a producer/consumer/security rationale and boundary tests.

## Step 6: Implement custom or polymorphic serialization

READ `references/serializers-polymorphism.md`.

1. PREFER generated/built-in serializers.
2. USE contextual serialization for externally registered type-specific policy; use polymorphic serialization only for a declared hierarchy protocol.
3. USE sealed hierarchies for closed sets; register every open-hierarchy subtype in `SerializersModule`.
4. SERIALIZE through the intended static base type when a discriminator is required.
5. For custom `KSerializer`, keep `SerialDescriptor`, encoder calls, decoder branches, nullability, defaults, and element indexes consistent.
6. USE a unique stable descriptor serial name and test with more than one format when claiming format independence.

Completion: serializer registration, static type, discriminator, descriptor, and round-trip behavior are explicit.

## Step 7: Evolve schemas safely

1. CLASSIFY add/remove/rename/type/nullability/default/discriminator/field-number change for both old-reader/new-writer and new-reader/old-writer directions.
2. PRESERVE old serialized names with `@SerialName`; do not reuse ProtoBuf numbers or polymorphic discriminator values.
3. ADD fields with compatible defaults when old payloads must decode; test explicit `null` separately from missing.
4. KEEP unknown-key policy aligned with rolling-upgrade direction; ignoring unknown keys helps old readers but can hide misspelled/forbidden fields.
5. USE explicit migration/transforming serializers only when the compatibility matrix requires them; retain old fixtures.

Completion: old/new compatibility tests cover every supported upgrade direction and rejected payload.

## Step 8: Test observable wire behavior

READ `references/testing-troubleshooting.md`.

1. ASSERT canonical encoded bytes/text against golden fixtures.
2. DECODE oldest supported fixtures and payloads from other implementations.
3. TEST missing required/optional fields, explicit null, unknown/duplicate keys, defaults, malformed/deeply nested input, polymorphic unknown subtype, numeric boundaries, Unicode, custom serializer/constructor exception propagation, and privacy-safe errors as applicable.
4. TEST custom serializer descriptor and encode/decode symmetry; fuzz/property-test untrusted decoders where supported.
5. For experimental binary formats, validate against an independent implementation/schema and preserve exact bytes.

Completion: tests fail on plausible wire breakage and prove supported compatibility directions.

## Step 9: Verify and report

1. COMPILE serializer generation on every intended target.
2. RUN golden encode, old-fixture decode, invalid-input rejection, polymorphic/custom serializer, and shrinker/release build where relevant.
3. INSPECT descriptor names/elements and exact encoded form.
4. COPY `assets/serialization-report.md`; fill versions, format instance/options, schema table, compatibility matrix, serializers/modules, payload fixtures, commands/results, security/privacy controls, and limitations.

## Available Scripts

Finn code mode: if `run_script` lists `bash`, set `code` to `bash(command=...)` with the shell example and its required working directory. Otherwise use the CLI directly. Stop on denial.

Run from the skill package; `--root` points to the target repository.

| Script | When to run | Command |
| --- | --- | --- |
| `scripts/inspect-project.py` | Find serializer plugin/runtime setup and candidate wire call sites before diagnosis or migration. | `uv run --script scripts/inspect-project.py --root path/to/target-project --json` |

## Examples

Keep the wire key `name` when renaming the Kotlin property and decode a stored fixture without the new `locale` field:

```kotlin
import kotlinx.serialization.SerialName
import kotlinx.serialization.Serializable
import kotlinx.serialization.json.Json

@Serializable
data class Profile(@SerialName("name") val displayName: String, val locale: String = "en")

fun verifyOldFixture() {
    val oldPayload = """{"name":"Ada"}"""
    check(Json.decodeFromString(Profile.serializer(), oldPayload) == Profile("Ada", "en"))
}
```

Also feed an independently encoded new payload containing `"locale":"fr"` to the old reader. If that reader rejects unknown keys, an added default proves only new-reader/old-writer compatibility.

## Troubleshooting

Reproduce using the exact format instance, serializer, static type, payload, version, and platform. Check the descriptor and registered `SerializersModule` before adding contextual fallbacks. Fix the schema/configuration at the failing boundary; never relax unrelated boundaries. Re-run the focused fixture and checks for supported compatibility directions.

- `.serializer()` unresolved -> apply matching Kotlin serialization compiler plugin to the compiling module/source set and rebuild.
- `Serializer for class ... is not found` -> verify annotation/generated serializer, static type, contextual/polymorphic registration, and plugin execution.
- Unknown key -> verify payload spelling/version and boundary policy before enabling `ignoreUnknownKeys` narrowly.
- Missing field -> add/restore compatible default or migration; nullable without default is still required when absent.
- Polymorphic subtype not registered -> register it in the format's `SerializersModule` and stabilize `@SerialName`.
- Class discriminator collides with property -> rename/stabilize discriminator or property serial name; test old payloads.
- Android release fails only after shrinking -> inspect bundled rules and named companion-object keep requirements.
- Exception leaks input -> disable serialization debug input where supported and sanitize logs/errors.
