---
name: maven-central-publishing
description: "Use for Sonatype Central Portal accounts, namespaces, tokens, signed Maven/Gradle releases and snapshots, OSSRH migration, or deployment failures. Don't use for private Nexus or dependency setup."
compatibility: "Targets the Sonatype Central Portal. Refresh official documentation before onboarding or release: terms, publishing limits, APIs, plugins, namespace rules and snapshot behavior can change. Inspector supports Maven/Gradle/JReleaser text configuration and requires Python 3.11+."
metadata:
  category: "build-delivery"
  author: "Philipp Grosswiler"
  tags: "maven-publication"
  source: "https://central.sonatype.org/register/central-portal/"
  sourceVersion: "Central Publishing Maven Plugin 0.12.0; Sonatype OSSRH Sunset and Publishing Limits documentation checked 2026-12-18; Publisher API authentication/deployment lifecycle checked 2026-11-17"
  createdBy: "github-copilot/gpt-5.6-sol"
  createdAt: "2026-09-06T13:28:03+02:00"
  updatedBy: "github-copilot/claude-opus-5.6"
  updatedAt: "2027-01-01T16:05:25+01:00"
---

# Maven Central publishing

## Purpose

Set up a namespace, and build, validate and publish signed components through the Sonatype Central Portal.

## Prerequisites

A Central Portal account with a verified namespace that covers every `groupId`, a Portal user token, and a PGP key. The inspector needs Python 3.11+.

## Limitations

A published release can never be changed or deleted; a mistake needs a new version. A successful upload is not a publication. Private repositories and dependency consumption are out of scope.

## Ask before acting

Get the user's explicit confirmation for each of these, at the moment of the action:

- Creating an account, namespace, token or verification repository, or accepting terms. The user must read the [Publisher Terms](https://central.sonatype.org/publish/producer-terms/).
- **Publishing.** Show the account, namespace, every coordinate and version, source commit, deployment ID, validation state, and that it cannot be undone. Approval to set up or validate is not approval to publish.

Keep `USER_MANAGED` publishing unless the owner has chosen automatic release. Publish the deployment that was validated; do not rebuild in between. After a timeout, query the deployment before you retry.

## Route

- Accounts, namespaces, DNS proof, organizations: [account and namespace](references/account-namespace.md)
- Files, POM, signatures, checksums: [artifacts and signing](references/artifacts-signing.md)
- Maven, Gradle, API, OSSRH migration, snapshots, limits: [publishing routes](references/publishing-routes.md)
- Tokens, CI and error messages: [CI and troubleshooting](references/ci-security-troubleshooting.md)

Use `kotlin-multiplatform` for KMP publications, `kotlin-gradle` for build mechanics and `dokka` for the javadoc JAR.

## Traps

- **Signing subkeys fail.** Central recognizes signatures only from the primary key.
- **Verifying too early.** If you click Verify before the DNS record resolves, the negative answer is cached and delays the proof.
- **Maven 4.** The official plugin 0.12.0 [does not work with Maven 4.x](https://github.com/sonatype-nexus-community/central-publishing-maven-plugin/issues/7). Use Maven 3.
- **OSSRH tokens.** They give 401 everywhere. OSSRH shut down on 2025-06-30, and its staging replacement also needs a Portal token.
- **Invisible deployment.** Uploads from `maven-publish` or `maven-deploy-plugin` to the staging API stay out of the Portal until an extra `POST`. See [publishing routes](references/publishing-routes.md#ossrh-staging-api).
- **Commercial artifacts.** Since 2026-10-01 they need Publisher Pro, whatever their license or size.

## Example

Bundle contents for `com.example:demo:1.2.3`, before signatures and checksums:

```text
com/example/demo/1.2.3/demo-1.2.3.pom
com/example/demo/1.2.3/demo-1.2.3.jar
com/example/demo/1.2.3/demo-1.2.3-sources.jar
com/example/demo/1.2.3/demo-1.2.3-javadoc.jar
```

With Maven and the official plugin 0.12.0, build it without uploading:

```bash
mvn clean deploy -DskipUpload=true
unzip -l target/central-publishing/central-bundle.zip
```

## Available Scripts

Finn code mode: if `run_script` lists `bash`, set `code` to `bash(command=...)` with the shell example and its required working directory. Otherwise use the CLI directly. Stop on denial.

Run from the skill package; `--root` points to the consumer repository. The inspector reads regular UTF-8 config up to 2 MB, skips symlinks and generated directories, and reports paths, not credential values. It neither runs the build nor contacts Central.

| Script | When to run | Command |
| --- | --- | --- |
| `scripts/inspect-project.py` | Locate Maven, Gradle, or JReleaser publication signals and flag warnings with a nonzero exit. | `python3 scripts/inspect-project.py --root /path/to/target/project --strict --json` |
