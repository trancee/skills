# Migration and troubleshooting

## DGP v1 to v2

Set `org.jetbrains.dokka.experimental.gradle.pluginMode=V2EnabledWithHelpers` only while migrating. The helpers only keep build scripts that name v1 tasks compiling. When all v1 code is gone, switch to `V2Enabled` or, on 2.1.0+, remove the flag.

| v1 | v2 |
|---|---|
| `tasks.withType<DokkaTask>`, `tasks.dokkaHtml` | top-level `dokka {}` |
| output options on the task | `dokkaPublications` |
| source and API options on the task | `dokkaSourceSets` |
| `dokkaHtml` task | `dokkaGenerate` or `dokkaGeneratePublicationHtml` |
| `dokkaHtmlMultiModule`, `DokkaCollectorTask` | `dokka(project(...))` dependencies |
| `Visibility.PUBLIC` | `VisibilityModifier.Public` |
| `URL(...)` in source links | URI or string helpers |
| plugin JSON maps | typed `pluginsConfiguration` |
| GFM, Jekyll | not available |

Compare old and new output. Module paths change, which breaks published links.

Going to 2.3.0 or later, also delete `org.jetbrains.dokka.experimental.tryK2` and `.tryK2.noWarn`. There is no K1 to fall back to.

## Failures

- **Task missing:** plugin applied in another module, or a v1 task name.
- **Module missing:** no plugin in the child, or no `dokka(project(...))`.
- **Types unresolved:** wrong source roots, platform or classpath, or generated sources that are not registered. In mixed Java and Kotlin code on 2.3.0, upgrade to 2.3.1 first. It also fixes constructor-parameter links, links to external top-level callables, and `@inheritDoc`.
- **Duplicate declarations in Android variants:** upgrade to 2.2.0 or later before adding source roots by hand.
- **Missing docs for generated code:** `suppressGeneratedFiles`, effective since 2.2.0.
- **Out of memory or metaspace:** set `dokkaGeneratorIsolation = ProcessIsolation { maxHeapSize = "4g" }`. `ClassLoaderIsolation()` shares Gradle's memory instead.
