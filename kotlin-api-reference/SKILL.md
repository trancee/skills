---
name: kotlin-api-reference
description: "Verifies Kotlin ecosystem API signatures, platform availability, opt-ins, and deprecations against release source. Use when resolving overloads or comparing releases. Do not use for Dokka generation."
compatibility: "Requires access to official Kotlin API portals or versioned source. API portals may document current releases and link moving master branches; verify against the project's exact dependency version. Helper requires Python 3.11+ and defusedxml; run with uv."
metadata:
  category: "kotlin-multiplatform"
  author: "Philipp Grosswiler"
  tags: "kotlin-tooling"
  source: "https://kotlinlang.org/docs/api-references.html"
  sourceVersion: "Kotlin API references; Kotlin v2.5.0@9e595e8c8769c928d75875e38cf9daa27f10105e"
  createdBy: "github-copilot/gpt-5.6-sol"
  createdAt: "2026-08-30T14:52:35+02:00"
  updatedBy: "github-copilot/claude-opus-5.6"
  updatedAt: "2027-01-01T16:01:45+01:00"
---

# Kotlin API reference

## Purpose

Confirm that a Kotlin API exists, with the right signature, on the version and platform a project uses. Covers the official libraries in the catalog below. Use `kotlin-binary-compatibility` to compare your own library's ABI and `dokka` to generate docs.

## Prerequisites

Know the resolved version for the source set that makes the call. The inspector reads declared versions only; BOMs, constraints and lock files can change them, so confirm with `./gradlew :module:dependencies`. For a Gradle plugin API, match the KGP version, not the stdlib. For compiler-plugin APIs such as serialization, check the plugin and the runtime separately.

## Limitations

The portals show only current releases, and some source links point to a moving `master`. Neither proves what an older version contains. A signature does not prove behaviour, and one platform's implementation does not prove another's.

## Look up an API

1. Open the library's portal and find the overload whose receiver and parameters match the call. One page can group many: `map` covers arrays, `Iterable` and `Map`.
2. Read the platform labels on that overload, not on the page. A multiplatform class can have JVM-only members.
3. Check `Since`, deprecation level and opt-in markers.
4. If the portal's version differs from the project's, open the same source path at the dependency's release tag and use that.
5. If overload choice or availability is still unclear, compile a small probe in the real source set. The compiler's answer is final.

Examples:

- `Json.decodeFromStream` is labelled JVM and experimental, so `commonMain` cannot call it although `Json` itself is common.
- [`KCallable.container`](https://kotlinlang.org/api/core/kotlin-stdlib/kotlin.reflect/-k-callable/container.html) says `Since Kotlin 2.5`. A project on 2.4 does not have it, even if the IDE shows the page.

## Compare two releases

Compare the source at both tags for the same artifact and platform. Look for these:

- A declaration that seems removed may have moved to another package or module.
- A new overload can change which one existing source resolves to.
- Changed `inline` bodies and `const` values reach consumers only when they recompile.
- An `actual typealias` exposes platform members that the common declaration lacks.

## Catalog

From the [official index](https://kotlinlang.org/docs/api-references.html):

| Family | Common coordinates | API root | Source repository |
|---|---|---|---|
| Kotlin stdlib | `org.jetbrains.kotlin:kotlin-stdlib*` | https://kotlinlang.org/api/core/kotlin-stdlib/ | https://github.com/JetBrains/kotlin |
| kotlin.test | `org.jetbrains.kotlin:kotlin-test*` | https://kotlinlang.org/api/core/kotlin-test/ | https://github.com/JetBrains/kotlin |
| Coroutines | `org.jetbrains.kotlinx:kotlinx-coroutines-*` | https://kotlinlang.org/api/kotlinx.coroutines/ | https://github.com/Kotlin/kotlinx.coroutines |
| Serialization | `org.jetbrains.kotlinx:kotlinx-serialization-*` | https://kotlinlang.org/api/kotlinx.serialization/ | https://github.com/Kotlin/kotlinx.serialization |
| kotlinx-io | `org.jetbrains.kotlinx:kotlinx-io-*` | https://kotlinlang.org/api/kotlinx-io/ | https://github.com/Kotlin/kotlinx-io |
| kotlinx-datetime | `org.jetbrains.kotlinx:kotlinx-datetime*` | https://kotlinlang.org/api/kotlinx-datetime/ | https://github.com/Kotlin/kotlinx-datetime |
| Immutable collections | `org.jetbrains.kotlinx:kotlinx-collections-immutable*` | https://kotlinlang.org/api/kotlinx.collections.immutable/ | https://github.com/Kotlin/kotlinx.collections.immutable |
| Kotlin Gradle plugins | `org.jetbrains.kotlin:kotlin-gradle-plugin*` | https://kotlinlang.org/api/kotlin-gradle-plugin/ | https://github.com/JetBrains/kotlin |
| Kotlin metadata JVM | `org.jetbrains.kotlin:kotlin-metadata-jvm` | https://kotlinlang.org/api/kotlinx-metadata-jvm/ | https://github.com/JetBrains/kotlin |
| Ktor | `io.ktor:*` | https://api.ktor.io/ | https://github.com/ktorio/ktor |
| Compose Material3 | Compose Material3 artifacts | https://kotlinlang.org/api/compose-multiplatform/material3/ | https://github.com/JetBrains/compose-multiplatform-core |

## Available Scripts

Finn code mode: if `run_script` lists `bash`, set `code` to `bash(command=...)` with the shell example and its required working directory. Otherwise use the CLI directly. Stop on denial.

Run from the skill package and pass the target project's path explicitly.

| Script | When to run | CLI |
| --- | --- | --- |
| [inspect-project.py](scripts/inspect-project.py) | Locate Kotlin ecosystem dependencies in Gradle or Maven files and map them to official portals and repositories. | `uv run --script scripts/inspect-project.py --root /path/to/target-project --json` |

Example: map an explicit release without relying on project declarations:

```bash
uv run --script scripts/inspect-project.py \
  --coordinate org.jetbrains.kotlinx:kotlinx-coroutines-core:1.10.2 --json
```

Omit `--json` for human-readable output.
