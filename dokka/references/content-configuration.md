# Content configuration

## Visibility and warnings

Only public declarations are documented by default. `reportUndocumented` runs after the visibility, package and deprecation filters, so filtered declarations never warn. `failOnWarning` fails on any Dokka warning, after all messages are printed.

`suppressGeneratedFiles` is true by default and covers the build's generated directory. It has an effect only since 2.2.0, so generated code can disappear from the docs after an upgrade. `suppressAnnotatedWith` needs 2.3.0.

## Source links

Set a local directory, a remote URL and a line suffix per source set. The suffix is `#L` for GitHub and GitLab, `#lines-` for Bitbucket. Point the URL at the published tag or commit, not a branch, or line numbers drift.

## External links

Kotlin stdlib, JDK, Android SDK and AndroidX links are set up by default where they apply. For others, give a root URL ending in `/`. Set `packageListUrl` when Dokka cannot find the package list. `offlineMode=true` leaves remote types unlinked.

## Module and package pages

`includes` takes Markdown files whose level-one headings must match exactly:

```markdown
# Module exact-module-name

Module description.

# Package com.example.api

Package description.
```

Text belongs to the heading above it, up to the next `Module` or `Package` heading.

## KDoc links

Dokka 2.3.0 always uses the KEEP-0389 rules. In 2.2.x they are off unless `org.jetbrains.dokka.analysis.enableExperimentalKDocResolution` is set. Ambiguous links can resolve differently after the upgrade, so compare them in the output. 2.3.0 also renders companion extensions, and Javadoc `@snippet`, Markdown comments and `<h4>`–`<h6>`.

## Samples

Add the sample roots to the source set and refer to functions with `@sample`. Dokka does not compile samples; compile them in the build. For runnable samples since 2.2.0, add `plugin-kotlin-playground-samples`.
