# Migrate from binary-compatibility-validator to KGP

| Legacy | Built-in (KGP 2.4.0+) |
| --- | --- |
| Plugin in the root project | `kotlin { abiValidation() }` in every published module |
| `apiCheck` | `checkKotlinAbi` |
| `apiDump` | `updateKotlinAbi` |
| `ignoredProjects` | do not call `abiValidation` in those modules |
| `ignoredPackages`, `ignoredClasses` | `filters { exclude { byNames } }`; a package needs a `**` suffix |
| `nonPublicMarkers` | `filters { exclude { annotatedWith } }` |
| `validationDisabled` | do not call `abiValidation`; before 2.4.0, `enabled.set(false)` |
| `apiDumpDirectory` | `referenceDumpDir` |
| `strictValidation = true` | `keepLocallyUnsupportedTargets.set(false)` |
| `apiBuild.inputJar` | `binariesSource`, usually `MAVEN_PUBLICATIONS`; not with Android |

For KGP 2.2.0 through 2.3.21, use the older names in the [version table](../SKILL.md#built-in-validation-by-kgp-version). Before 2.3.20, also connect the check task to `check`.

1. Run `apiCheck` on unchanged source.
2. Enable built-in validation with a separate `referenceDumpDir`. Both validators use `api/` by default, so the update task would overwrite the legacy baseline.
3. Compare the two dumps per module and target. Explain every difference.
4. Remove one public member and confirm that both validators fail.
5. Switch CI, then remove the old plugin, its configuration and its dumps in one change.

If the built-in validator cannot reproduce a required check, keep the plugin and report the reason.
