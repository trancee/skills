# Spotless adoption and troubleshooting

## Ratchet

`ratchetFrom("origin/main")` or `<ratchetFrom>origin/main</ratchetFrom>` checks only files changed since that ref. Shallow CI clones do not have it, so fetch the ref with enough history. Do not fall back to `HEAD`.

Choose either one repository-wide formatting commit or a ratchet. Do not mix a repository-wide apply with code changes.

## Line endings and encoding

Spotless follows `.gitattributes` by default (`GIT_ATTRIBUTES_FAST_ALLSAME`) and assumes UTF-8. Fix line endings in `.gitattributes`, not with a Spotless override. On an encoding error, find the file's real encoding, then convert the file or correct the setting.

## Check fails after apply

The steps are not idempotent: formatting the output again changes it. Spotless handles formatters that settle or cycle, but stops after a limited number of attempts if they keep diverging. Run one format on its own, remove steps from the end until it is stable, then fix or reorder the last pair.

## Lints

Some steps report problems that `apply` cannot fix. Fix the source first. To suppress one, match path, step and code narrowly with `suppressLintsFor` (Gradle) or `lintSuppressions` (Maven). `ignoreErrorForStep`, `ignoreErrorForPath`, `enforceCheck(false)` and skip properties hide real failures.

## Targets and tools

- Biome formats nothing: its own config may exclude the files. Give Spotless a separate Biome config that extends the project's.
- Eclipse formatter cannot resolve P2 dependencies: prefer an Eclipse version with an embedded lockfile, which avoids the P2 query.
- A native command must read source on stdin and write only formatted source to stdout. Log output on stdout ends up in the file.
- Java 25 `import module` needs google-java-format 1.30.0 or later.
- A file that does not parse fails the check. Fix it, or exclude it narrowly with a reason.
