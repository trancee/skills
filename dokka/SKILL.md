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
  updatedBy: "github-copilot/gpt-6.2-sol"
  updatedAt: "2026-12-22T19:03:24+01:00"
---

# Dokka

## Purpose

Generate, customize, aggregate, or publish Kotlin and mixed Kotlin/Java API docs; diagnose generation failures or migrate DGP v1 to v2. Use `kotlin-gradle` for build/toolchain issues independent of Dokka. Prose docs, KDoc style without generation, standalone Java javadoc, and development of Dokka itself are out of scope.

## Prerequisites

Identify the runner, modules/source sets, build versions, existing Dokka mode, and output consumer. For Gradle, the guide requires Gradle 7.6+, KGP 1.9+, and AGP 7.0+ where applicable; also satisfy the selected KGP's compatibility matrix. Keep all `org.jetbrains.dokka` artifacts/plugins on one verified version.

## Limitations

Prefer HTML. Require explicit acceptance for Alpha formats and experimental Maven Javadoc goals (`dokka:javadoc`, `dokka:javadocJar`); DGP v2 does not support Markdown/Jekyll generation. Since 2.1.0, DGP v2 and K2 are defaults; 2.3.0 removes K1 and makes `org.jetbrains.dokka.experimental.tryK2` and its `.noWarn` companion ineffective.

## Step 1: Confirm runner and version

Read the current [Dokka introduction](https://kotlinlang.org/docs/dokka-introduction.html), selected runner guide, and [latest release](https://github.com/Kotlin/dokka/releases/latest) before changing versions. Use DGP v2 for new Gradle integrations.

## Step 2: Inspect configuration

Use the [inspector](#scripts) to locate plugin versions, legacy DGP APIs, migration flags, Dokka dependencies/plugins, aggregation edges, source-set options, warning policy, outputs, and runner configuration. Confirm findings with wrapper tasks, Maven's effective POM, or CLI help; resolve aliases/properties before editing.

Completion: helper evidence and effective build configuration agree.

## Step 3: Define the API-documentation contract

1. DEFINE documented modules/source sets/platforms and visibility boundary.
2. DEFINE required KDoc/Javadoc coverage, warning policy, deprecated/generated/inherited-member policy, package exclusions, samples, source links, and external links.
3. DEFINE output format, output directory, branding/assets, multi-project navigation, archive classifier, and publishing task.
4. PIN source links to the published source revision when durable links matter.
5. KEEP inferred source roots/classpaths unless generation proves inference wrong; manual roots/classpaths can silently omit platform sources.

Completion: every documented and suppressed scope has a rationale; output and CI acceptance are checkable.

## Step 4: Configure the runner

- Gradle/DGP v2 -> READ `references/gradle-v2.md`.
- Maven or CLI -> READ `references/maven-cli.md`.
- source sets, links, samples, module/package pages, visibility, warnings -> READ `references/content-configuration.md`.
- DGP v1 migration or generation failure -> READ `references/migration-troubleshooting.md`.
- output formats, customization, archives, publication -> READ `references/output-publishing.md`.

REUSE the repository's version catalog, convention plugin, wrapper, Maven parent, and publication pattern. Introduce no parallel configuration seam.

Completion: the intended runner exposes the exact generation task/goal and resolves all Dokka plugins.

## Step 5: Configure content and links

1. CONFIGURE shared module settings at top-level, format/output settings in `dokkaPublications`, and platform/API inputs in `dokkaSourceSets`.
2. PAIR `reportUndocumented=true` with `failOnWarning=true` only when undocumented public API must gate CI; otherwise record warnings as advisory.
3. VALIDATE each source-link local root against its remote URL and line suffix.
4. END every external documentation root URL with `/`; supply a local/remote package list when automatic discovery fails.
5. VALIDATE each include file uses exact `# Module <name>` and `# Package <qualified.name>` headings.
6. COMPILE or otherwise validate every `@sample` target; since Dokka 2.2, samples are non-runnable unless the playground plugin is added. In 2.3.0, validate ambiguous KDoc links under the new resolution rules, now unconditional, and Javadoc `@snippet`/Markdown comments where used.

Completion: declarations, links, samples, and include files resolve in generated output.

## Step 6: Aggregate multi-project documentation

1. APPLY Dokka to every documentable subproject.
2. SHARE configuration through the existing convention plugin; avoid new `subprojects {}`/`allprojects {}` cross-project configuration in DGP v2.
3. DECLARE every aggregation edge in the aggregator:
   ```kotlin
   dependencies {
       dokka(project(":library"))
   }
   ```
4. CHECK generated module paths. DGP v2 preserves the full project path; set `modulePath` only for an intentional compatibility URL.
5. GENERATE from the aggregator's full Gradle task path.

Completion: every intended module appears once and every inter-module link resolves.

## Step 7: Generate and inspect output

1. RUN the narrow generation task/goal (for example `./gradlew :library:dokkaGeneratePublicationHtml` for DGP v2 HTML or `./mvnw dokka:dokka` for Maven with a wrapper), then the publication/CI task.
2. OPEN generated entry pages and inspect navigation, signatures, source-set tabs, KDoc/Javadoc, samples, package/module pages, source links, external links, assets, and footer.
3. SEARCH generation output for unresolved links, warnings, duplicate pages, empty modules, and missing source sets.
4. SEED one undocumented visible declaration when warnings gate CI; require failure, document/fix it, then require success.
5. RE-RUN without source/config changes; require the Gradle task to become up-to-date/from cache where supported. For DGP v2 on 2.3.0+, also verify configuration-cache reuse and Project Isolation where enabled by the repository.

Completion: output is consumable, warnings match policy, and repeated generation is stable.

## Step 8: Package and publish

1. CONSUME `dokkaGeneratePublicationHtml` when another Gradle task needs the declared HTML output directory; use `dokkaGenerate` for normal all-format generation.
2. ATTACH the documentation archive through the repository's existing Maven/Gradle publication model; do not replace source artifacts.
3. VERIFY archive contents include the generated entry point and exclude transient caches.
4. PUBLISH to a disposable/local destination first; resolve the produced classifier and inspect repository metadata.

Completion: the local publication contains the intended documentation artifact and links to its source revision.

## Step 9: Migrate DGP v1 to v2

1. READ `references/migration-troubleshooting.md` and enable `V2EnabledWithHelpers` only during migration.
2. MOVE task-based configuration to top-level `dokka {}` DSL, JSON plugin configuration to typed `pluginsConfiguration`, and implicit multi-module tasks to `dokka(project(...))` dependencies. When upgrading to 2.3.0, remove ineffective K2-selection flags and validate output without a K1 fallback or old KDoc-resolution flag.
3. REPLACE legacy `dokkaHtml`/`dokkaHtmlMultiModule` consumers with publication tasks and account for changed module paths.
4. REPLACE unsupported output formats with a supported output contract before cutting over consumers.
5. RUN generation plus build/configuration-cache checks.
6. REPLACE helpers with `V2Enabled` after every legacy API is removed.

Completion: no DGP v1 API/helper remains and the output contract is preserved or intentionally migrated.

## Step 10: Report completion

COPY `assets/integration-report.md`; fill exact versions, runner/mode, modules/source sets, visibility/content policy, formats/tasks, plugins, links, warning proof, output inspection, publication artifact, migration changes, and limitations.

## Scripts

Finn code mode: if `run_script` lists `bash`, set `code` to `bash(command=...)` with the shell example and its required working directory. Otherwise use the CLI directly. Stop on denial.

Run from the skill package; `--root` points to the target repository.

| Script | When to run | Command |
| --- | --- | --- |
| `scripts/inspect-project.py` | Inventory Dokka setup before installing, migrating, or diagnosing missing output. | `uv run --script scripts/inspect-project.py --root path/to/target-project --json` |

## Troubleshooting

- Plugin/task missing -> verify plugin application, DGP mode, module ownership, version catalog, and full task path.
- Undocumented warnings do not fail -> verify both `reportUndocumented` and publication `failOnWarning` at the effective scope.
- Types/links unresolved -> inspect inferred classpath/source roots/platform, external package list, trailing slash, and offline mode before manual overrides.
- Multi-project output incomplete -> verify Dokka applies to each child and every `dokka(project(...))` edge exists.
- Out of memory -> tune `ProcessIsolation.maxHeapSize` or test `ClassLoaderIsolation`; measure Gradle plus generator memory.
- DGP v1 symbols compile under helpers -> finish migration; helpers mask removed APIs and are not the final state.
- CLI fails to start -> align every Dokka/plugin dependency version and inspect `-help`; classpath entries use the documented semicolon separator.
