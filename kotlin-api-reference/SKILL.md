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
  updatedBy: "github-copilot/gpt-6.2-sol"
  updatedAt: "2026-12-22T19:03:24+01:00"
---

# Kotlin API reference

## Purpose

Find the canonical declaration and verify what is available to a caller: the matching overload, extension, or expect/actual signature; `Since`, opt-in, and deprecation metadata; or changes between releases. Cover official Kotlin, kotlinx, Ktor, Kotlin Gradle plugin, Kotlin metadata, and Compose Material3 references in the [catalog](references/catalog.md).

Use language-server or source navigation for project-local symbols, Dokka for generating API docs, and Kotlin development for implementation work. Use the owning library's references for third-party or Java-only APIs outside this catalog.

## Prerequisites

- Access to the official API portal or versioned upstream source. For project questions, locate the calling module and source set and use the project's build tool to confirm the selected dependency or run a minimal probe.
- To run the bundled inspector, use `uv` with Python 3.11+; the script declares its `defusedxml` dependency.

## Limitations

- The inspector maps declarations to portals and repositories; it does not resolve dependencies. Prove the version in the relevant module/source set before making availability claims.
- Current-only docs and moving source links do not establish an older release's contract. A signature alone does not establish runtime behavior, and one platform's implementation does not establish another's.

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

## Step 1: Identify the exact API question

Record the symbol's fully qualified name (or candidate names), declaration kind, receiver, argument types, return context, artifact/module, dependency and Kotlin versions, platform, and source set. Identify whether the question is about declaration lookup, availability, overload selection, behavior, or a release change.

Completion: the question identifies a symbol, artifact, version, and platform, with any unknowns called out for verification.

## Step 2: Prove the effective dependency

Use the inspector for candidate coordinates and Kotlin plugin/stdlib versions. Validate declarations against the build tool's effective dependency graph: aliases, BOMs, constraints, parent properties, and locks. For plugin APIs match the plugin version; verify runtime and compiler-plugin versions separately when both matter.

Completion: the effective artifact and version for the relevant source set, or the standalone release being queried, are identified.

## Step 3: Select the authoritative reference

Use the catalog to map the artifact family to its official API portal and source repository.

1. OPEN the library's official API root, then select the module/package before searching the symbol.
2. PREFER a declaration page over narrative guides, search snippets, or generated summaries.
3. If the portal exposes a version selector, select the project's exact version. If it exposes current docs only, mark the page provisional and continue to versioned source.
4. FOLLOW the declaration's source link, but inspect whether it targets a release tag/commit or moving `master`/`main`.

Completion: canonical declaration page and exact-version source candidate are identified.

## Step 4: Resolve the exact declaration

Read [declarations and platforms](references/declarations-platforms.md). If overload, platform, or moving-source ambiguity persists, follow the matching [lookup example](references/lookup-examples.md).

1. ENUMERATE every overload on the page; match receiver, parameter types/order/defaults, type parameters/bounds, return type, and modifiers.
2. CHECK whether the API is a member, extension, top-level declaration, constructor/factory, expect/actual declaration, or typealias.
3. CHECK platform/source-set labels for the matched overload, not only the page title.
4. RECORD `Since Kotlin`/library version, deprecation level/replacement, experimental/opt-in annotations, and platform constraints.
5. For extension ambiguity, prove imports and static receiver type in the caller.

Completion: one signature or a clearly enumerated overload set matches the calling context.

## Step 5: Verify version and source

Read [version and source verification](references/version-source-verification.md).

1. COMPARE the dependency version with API-page version metadata and source-link ref.
2. When they differ or are absent, inspect the source at the dependency's release tag/commit and the release notes between versions.
3. CONFIRM declaration signature, annotations, platform source set, and implementation location in that ref.
4. For inline/const APIs, treat source body/value as consumer-relevant; signatures alone are insufficient.
5. Record unresolved version provenance explicitly; do not substitute latest behavior.

Completion: availability and contract are supported by exact-version documentation or source.

## Step 6: Verify behavior claims

1. SEPARATE documented contract from implementation detail.
2. USE source only to answer behavior left unspecified by the API contract; label implementation-dependent findings.
3. COMPILE a minimal probe against the project's actual dependency/target for overload resolution, opt-in, type inference, or platform availability.
4. RUN a focused behavioral probe/test only when the question concerns observable runtime behavior.

Completion: each behavior claim is contract-backed or explicitly implementation-specific and exercised where needed.

## Step 7: Compare API versions

For release comparisons only:

1. PIN both versions and the same artifact/module/platform.
2. COMPARE declaration signatures, source-set labels, annotations, Since/deprecation metadata, and source implementations.
3. READ release notes/migration guides for intentional changes.
4. DISTINGUISH absent API, renamed/moved API, overload addition, behavior change, and documentation-only change.
5. COMPILE the same probe against both versions when compatibility is material.

Completion: every stated version difference has evidence from both sides.

## Step 8: Report the answer

Use the [API evidence template](assets/api-evidence.md) to record the query, resolved coordinate, platform/source set, matching declaration and annotations, and the evidence and limits of the answer. Cite the canonical declaration and exact-version source or release notes. Quote only the signature or contract needed.

## Troubleshooting

| Symptom | Resolution |
| --- | --- |
| The symbol appears on several pages | Qualify the package, artifact, and receiver, then match the specific overload. |
| A documented call does not compile | Check the effective artifact version, source set, imports, opt-in, and compiler/plugin version. |
| The portal is current-only or the source link moves | Reopen the source at the dependency's release tag or commit; label the portal current-only when appropriate. |
| The common declaration differs by platform | Inspect the `expect` declaration and the relevant `actual` or platform overloads. |
| Docs and source leave runtime behavior unclear | Run a focused probe on the actual target, or report that behavior as unspecified. |
