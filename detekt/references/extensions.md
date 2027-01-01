# Custom rules and 2.x migration

## Custom rules

- Declare `detekt-api` as `compileOnly`, and add the plugin with `detektPlugins(...)`. Its version must match the engine.
- Register the provider in `META-INF/services/dev.detekt.api.RuleSetProvider`. 1.x uses `io.gitlab.arturbosch.detekt.api.RuleSetProvider`.
- Test a violation, a clean case and the configuration. Test a type-aware rule with the analysis test utilities of the same release.

2.x type-aware rules use Kotlin Analysis API, not K1 `BindingContext`. Alpha.8 switches to official Kotlin Analysis API 2.5.0 artifacts; `detekt-api` no longer exposes `kotlin-compiler`, and declarations such as `analyze` moved to `org.jetbrains.kotlin.analysis.api.session`. Compile each custom rule against the exact release and run type-aware fixtures before adopting it. See [alpha.8 release notes](https://github.com/detekt/detekt/releases/tag/v2.0.0-alpha.8) and the [migration guide](https://detekt.dev/docs/next/introduction/migration).

## 1.x -> 2.x map

- plugin `io.gitlab.arturbosch.detekt` -> `dev.detekt`
- Maven/package prefix -> `dev.detekt`
- formatting artifact -> `detekt-rules-ktlint-wrapper`; alpha.8 uses ktlint 2.0.0. Recheck formatter config and autocorrect output independently from analysis findings
- rules modules renamed: comments, empty-blocks, potential-bugs; standard-library ruleset added
- task imports -> `dev.detekt.gradle.*`
- report IDs `xml`/`md` -> `checkstyle`/`markdown`; txt removed
- config removes `maxIssues`, weights, `excludeCorrectable`, `output-report`; severity now info/warning/error per YAML
- threshold keys mostly `allowed...`; YAML types strict
- some rule IDs renamed/split/removed; update config, baseline, suppressions
- 1.x baseline readable; regenerate only after migrated analysis passes and diff is reviewed
- compiler plugin removed
- custom API: `Issue`/`Debt` removed, `CodeSmell` -> `Finding`, provider returns factories, aliases annotation-based, Analysis API replaces `BindingContext`

## Migration order

1. Record the 1.x findings and baseline, then update Java and Gradle.
2. Change plugin, artifacts and imports, then report IDs, rule names and YAML keys.
3. Rebuild and test the custom rules.
4. Run the light and the typed tasks and compare the findings. Regenerate the baseline only after this review.
