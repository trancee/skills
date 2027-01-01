---
name: dokka
description: "Generates Dokka API docs via Gradle, Maven, or CLI. Use for source sets, KDoc links/samples, HTML/Javadoc, aggregation, publishing, plugins, and DGP migration. Not for standalone Java javadoc."
compatibility: "Gradle, Maven, or CLI with a compatible Java runtime. The inspector uses uv, Python 3.11+, and inline defusedxml dependencies."
metadata:
  category: "documentation"
  author: "Philipp Grosswiler"
  tags: "gradle-tooling"
  source: "https://kotlinlang.org/docs/dokka-introduction.html"
  sourceVersion: "Dokka v2.3.1@f2ceafb1da6e79027e8dd5504b1fa9ed44a50057"
  createdBy: "github-copilot/gpt-5.6-sol"
  createdAt: "2026-08-30T14:08:32+02:00"
  updatedBy: "github-copilot/claude-opus-5.6"
  updatedAt: "2027-01-01T16:01:39+01:00"
---

# Dokka

## Purpose

Generate, aggregate and publish Kotlin and mixed Kotlin/Java API docs, and migrate the Dokka Gradle plugin (DGP) from v1 to v2.

## Prerequisites

Gradle with KGP 1.9+ and, for Android, AGP 7.0+; or Maven; or the CLI. Keep every `org.jetbrains.dokka` artifact and plugin on one version. The inspector needs `uv` and Python 3.11+.

## Limitations

HTML is the stable format. Javadoc, GFM and Jekyll output are Alpha, and Maven's `dokka:javadoc` and `dokka:javadocJar` are experimental; get agreement before relying on them. DGP v2 cannot generate GFM or Jekyll.

## Route

- Gradle setup, tasks, aggregation: [Gradle v2](references/gradle-v2.md)
- Maven or CLI: [Maven and CLI](references/maven-cli.md)
- Visibility, links, samples, package pages: [content](references/content-configuration.md)
- DGP v1 migration or failures: [migration](references/migration-troubleshooting.md)
- Formats, styling, javadoc JARs: [output and publishing](references/output-publishing.md)

Use `kotlin-gradle` for build problems unrelated to Dokka, and `diataxis` for prose docs.

## Version boundaries

| Version | Change |
|---|---|
| [2.1.0](https://github.com/Kotlin/dokka/releases/tag/v2.1.0) | DGP v2 and K2 analysis become the defaults. Running DGP v1 tasks is an error. Minimum Gradle is 7.6.3. |
| [2.2.0](https://github.com/Kotlin/dokka/releases/tag/v2.2.0) | Supports AGP 9 with built-in Kotlin and the Android KMP library plugin. `suppressGeneratedFiles` works; it was ignored before. `actual` inherits docs from `expect`. Overlapping Android source roots of variants are handled. `@sample` blocks are no longer runnable without `plugin-kotlin-playground-samples`. No more needless configuration-cache misses from reading all Gradle properties. |
| [2.3.0](https://github.com/Kotlin/dokka/releases/tag/v2.3.0) | K1 is removed, and `tryK2` flags do nothing. The new KDoc link resolution is always on. Adds Project Isolation, `suppressAnnotatedWith`, and the `WasmWasi` and `WasmJs` platforms. Fixes FreeMarker CVE-2026-84939 (path traversal). |
| [2.3.1](https://github.com/Kotlin/dokka/releases/tag/v2.3.1) | Fixes a 2.3.0 regression where Java code could not resolve Kotlin classes from the classpath, and Jackson CVE-2026-110879. Use this instead of 2.3.0. |

## Traps

- Applying Dokka to the root project does not document its children. Each child needs the plugin, and the aggregator needs a `dokka(project(...))` dependency for each.
- `reportUndocumented` only warns. The build fails only if the publication also sets `failOnWarning`. Test the gate once with an undocumented public declaration.
- External documentation URLs must end in `/`. Without it, links stay unresolved.
- Manual source roots or classpaths can silently drop platform sources. Keep the inferred ones unless the output proves them wrong.

## Example

```bash
./gradlew :library:dokkaGeneratePublicationHtml
```

Open the generated `index.html` and check source-set tabs, source links and external links. A green build does not prove that links resolve.

## Scripts

Finn code mode: if `run_script` lists `bash`, set `code` to `bash(command=...)` with the shell example and its required working directory. Otherwise use the CLI directly. Stop on denial.

Run from the skill package; `--root` points to the target repository.

| Script | When to run | Command |
| --- | --- | --- |
| `scripts/inspect-project.py` | Find Dokka versions, v1 APIs, flags, aggregation edges and outputs. It reads files only, so confirm aliases and properties with Gradle or the effective POM. | `uv run --script scripts/inspect-project.py --root path/to/target-project --json` |
