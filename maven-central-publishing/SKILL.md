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
  updatedBy: "github-copilot/gpt-6.2-sol"
  updatedAt: "2026-12-22T19:03:24+01:00"
---

# Maven Central Publishing

## Purpose

Onboard a verified namespace or prepare, validate, and publish signed Maven Central components using the correct Maven, Gradle, or Publisher API route.

## Prerequisites

Identify the intended Central Portal account/organization and publication build tool. Before uploading, require a verified namespace covering every `groupId`, a Portal token supplied through an approved secret store, and the authorized signing identity. The local project inspector needs Python 3.11+.

## Limitations

Published release coordinates cannot be modified, replaced, or deleted; corrections require a new version. Snapshots have separate routing and mutable retention. A successful upload is not publication, legal approval, or certification. Dependency consumption and non-Central repositories are out of scope.

## Step 1: Define the release contract

1. CLASSIFY account onboarding | namespace verification | first release | existing release | snapshot | OSSRH migration | CI automation | failed deployment.
2. IDENTIFY owner, exact `groupId:artifactId:version` set, packaging, modules, release versus snapshot, build tool, signing owner, publication route, staging policy, target account/organization, and whether the action stops before external publication.
3. READ the current [Central registration guide](https://central.sonatype.org/register/central-portal/), [Publisher Terms](https://central.sonatype.org/publish/producer-terms/), and applicable linked documentation before account, namespace, credential, or publish actions. For commercial-nature artifacts, usage warnings or high-volume releases, read the publishing limits branch in `references/publishing-routes.md` before promising a release path.
4. REQUIRE the user to review applicable terms. Never accept terms, create an account/namespace/token, disclose credentials, or publish on the user's behalf without explicit authorization for that exact action.
5. ROUTE KMP artifact topology to `kotlin-multiplatform`, Gradle/toolchain mechanics to `kotlin-gradle`, and API docs/Javadoc artifacts to `dokka`.

Completion: owner, coordinates, version, artifacts, route, staging mode, credentials boundary, and maximum authorized external action are explicit.

## Step 2: Inspect the publication project

1. Use the [inspector](#available-scripts) to locate publication plugins, coordinates, release/snapshot version, POM metadata, binary/sources/Javadoc artifacts, signing, checksums/bundle tasks, current/legacy endpoints, token indirection, automatic publication, and CI workflows.
2. TREAT every finding as a lead; inspect the effective Maven publication/POM and generated repository layout before concluding compliance.
3. READ `references/artifacts-signing.md` before modifying artifact composition or signing. READ `references/publishing-routes.md` before selecting endpoints/plugins/API calls.

Completion: every publication and credential input has one owner, all produced coordinates are enumerated, and legacy/automatic paths are visible.

## Step 3: Register account and namespace

READ `references/account-namespace.md`.

1. IF no account exists, prepare the chosen Google, GitHub, or local-login path and a valid accessible email. RECORD that the Central username cannot be renamed.
2. IF a namespace already exists, identify its Central Portal organization and administrators before creating anything; check legacy ownership records only to recover access to a migrated namespace.
3. SELECT the narrowest namespace matching the intended top-level `groupId`: auto-provisioned GitHub namespace, exact reversed owned domain, or supported hosted-personal namespace.
4. PREPARE the exact DNS TXT record or temporary public repository challenge. Verify the record/repository exists publicly before requesting verification; account for DNS NXDOMAIN caching.
5. STOP immediately before account creation, terms acceptance, namespace creation, verification submission, or organization invitation. Show exact account/provider, namespace, proof target/value, and side effect; obtain explicit user confirmation.
6. AFTER the user-authorized action, verify namespace status and organization membership in Central before configuring publication.

Completion: the intended account controls one verified namespace that contains every release `groupId`, with proof and administrators recorded.

## Step 4: Build Central-compliant components

1. ASSIGN immutable release versions; reject `SNAPSHOT` for a release deployment and reject reuse of any previously published coordinate/version.
2. GENERATE the primary artifact and POM. For non-`pom` packaging, generate sources and Javadoc JARs unless Central's current rules explicitly exempt that component.
3. POPULATE POM `name`, `description`, `url`, license name/URL/distribution, at least one developer, and SCM connection/developerConnection/URL from real project metadata.
4. PLACE every file under Maven repository layout derived from `groupId/artifactId/version`; use exact Maven filenames and keep all coordinates inside the verified namespace.
5. GENERATE detached ASCII-armored PGP `.asc` signatures for every artifact and POM, excluding checksum files. Generate required `.md5` and `.sha1`; add stronger checksums when the selected route/tool supports them.
6. BUILD a ZIP or `tar.gz` bundle only for routes that require one; include one or more complete components, no extra root directory, credentials, private keys, local metadata, or unrelated files, and remain below the current Portal size limit.

Completion: local staging layout contains complete uniquely versioned components, required metadata, signatures, checksums, and no secrets.

## Step 5: Configure credentials and signing safely

READ `references/ci-security-troubleshooting.md`.

1. GENERATE a Central Portal user token only after explicit user authorization. Record display name, owner, expiry, and storage location; capture the shown username/password exactly once without printing them.
2. USE Portal token credentials for Portal publishing. Never substitute legacy OSSRH credentials or the user's interactive password.
3. STORE token parts, PGP private key/passphrase, and CI variables in an approved secret store. Reference environment variables or injected Gradle/Maven properties; keep values out of source, command arguments, logs, reports, and build scans.
4. PIN the signing key fingerprint and verify public-key distribution policy. Use a noninteractive signing setup appropriate to CI without writing the key or passphrase into generated repository content.
5. ROTATE/revoke exposed or expired credentials before release. Verify masked logs with sentinel values before using real secrets.

Completion: all credentials are indirect, redacted, least-privileged, rotatable, and absent from versioned/build artifacts.

## Step 6: Select one publishing route

READ `references/publishing-routes.md`.

1. FOR Maven, prefer the current official Central Publishing Maven Plugin and configure its documented Central Portal flow.
2. FOR Gradle, select one maintained community Central Portal integration or JReleaser because Sonatype does not provide an official Gradle plugin; document ownership/version and avoid parallel publishers.
3. FOR direct integration, follow the Publisher API's documented `Authorization` header: its scheme is `Bearer` and its value Base64-encodes the Portal token's `username:password`; construct it in memory and preserve the returned deployment UUID.
4. FOR a pipeline still targeting retired OSSRH endpoints, confirm the migrated namespace in Central Portal, then replace the endpoints, credentials and close/release flow using the migration reference.
5. FOR snapshots, use only the current snapshot endpoint after namespace enablement; isolate `-SNAPSHOT` routing from releases and accept mutable retention behavior.
6. DEFAULT release staging to `USER_MANAGED`; avoid `AUTOMATIC` until a proven CI policy intentionally accepts irreversible publication immediately after validation.

Completion: exactly one route owns each release/snapshot publication and its endpoint, credentials, staging behavior, and rollback boundary are explicit.

## Step 7: Validate without publishing

1. RUN clean build, tests required by the project, POM generation, sources/Javadoc generation, signing, and local publication/bundle assembly. For the official Maven plugin 0.12.0, use `skipUpload=true` for bundle-only validation; `skipPublishing=true` excludes module artifacts and produces no bundle for that module.
2. INSPECT every generated path, filename, POM, signature, checksum, module/variant, and dependency scope; verify no coordinate collision or secret inclusion.
3. UPLOAD only to a non-publishing validation path when authorized. For Portal releases, create a `USER_MANAGED` deployment and wait for `VALIDATED` without publishing.
4. IF validation fails, preserve deployment ID and normalized errors, fix the source publication, rebuild from clean state, and use a new deployment. Drop the failed/test deployment when appropriate and authorized.
5. COPY `assets/central-release-report.md`; record namespace, exact coordinates, route, generated files, signatures, checksums, validation state, commands, and unverified conditions.

Completion: a clean immutable build is locally proven and, when authorized, Central reports `VALIDATED` while publication remains reversible.

## Step 8: Confirm, publish, and verify

1. PRESENT the exact account/organization, namespace, every coordinate/version, deployment UUID, route, `USER_MANAGED`/`AUTOMATIC` mode, validation result, and irreversible effect.
2. ASK for explicit point-of-risk confirmation immediately before `Publish`, `autoPublish`, an API publish request, or a command that performs either. Prior approval to configure or validate is not publication approval.
3. PUBLISH only the confirmed deployment. Never switch to `AUTOMATIC`, retry with a changed bundle, or publish additional modules without renewed confirmation.
4. TRACK deployment states (`PENDING`, `VALIDATING`, `VALIDATED`, `PUBLISHING`, `PUBLISHED`, `FAILED`) by UUID. Treat transport timeout as unknown state; query status before retrying.
5. AFTER `PUBLISHED`, verify the exact POM/artifacts/signatures/checksums from Central and dependency resolution through the canonical Maven Central consumer endpoint after propagation.
6. RECORD immutable release evidence and remove temporary bundles/secrets. If content is wrong, stop and prepare a corrected new version; never attempt replacement or deletion.

Completion: only explicitly confirmed coordinates are published, Central reports `PUBLISHED`, consumer resolution succeeds, and evidence contains no secrets.

## Available Scripts

Finn code mode: if `run_script` lists `bash`, set `code` to `bash(command=...)` with the shell example and its required working directory. Otherwise use the CLI directly. Stop on denial.

Run from the skill package; `--root` points to the consumer repository. The inspector reads regular UTF-8 config up to 2 MB, skips symlinks and generated directories, and reports paths, not credential values. It neither runs the build nor contacts Central.

| Script | When to run | Command |
| --- | --- | --- |
| `scripts/inspect-project.py` | Locate Maven, Gradle, or JReleaser publication signals and flag warnings with a nonzero exit. | `python3 scripts/inspect-project.py --root /path/to/target/project --strict --json` |

## Examples

For the illustrative JAR coordinates `com.example:demo:1.2.3`, a local bundle has the following entries before signatures and checksums are added:

```text
com/example/demo/1.2.3/demo-1.2.3.pom
com/example/demo/1.2.3/demo-1.2.3.jar
com/example/demo/1.2.3/demo-1.2.3-sources.jar
com/example/demo/1.2.3/demo-1.2.3-javadoc.jar
```

Use a namespace the publisher actually controls; sign and checksum the exact final files and verify the bundle has no enclosing directory.

## Troubleshooting

- Namespace verification fails -> confirm exact reversed domain or hosted-service challenge, public proof value, and DNS/repository visibility before retrying.
- DNS challenge returns NXDOMAIN -> wait for negative-cache expiry after publishing the exact TXT record; do not churn verification values.
- Migrated OSSRH namespace missing from Central Portal -> verify the account and organization, then follow Sonatype's recovery instructions; do not create a lookalike namespace.
- 401/403 -> verify Portal token username/password, expiry, account/namespace role, Base64 construction, and secret injection without logging values.
- Missing sources/Javadoc/signatures/POM fields -> fix publication generation and rebuild; never patch an uploaded bundle by hand.
- Deployment is `FAILED` -> retrieve validation errors by deployment UUID, correct source configuration, and create a new deployment.
- Deployment request times out -> query state by UUID/name before retrying to avoid duplicate releases.
- Version already published -> choose a new version; Central releases cannot be overwritten.
- Snapshot sent to release API or release sent to snapshots -> fail before upload and correct version/endpoint routing.

## Official references

- Registration: https://central.sonatype.org/register/central-portal/
- Namespace verification: https://central.sonatype.org/register/namespace/
- Requirements: https://central.sonatype.org/publish/requirements/
- Portal publishing: https://central.sonatype.org/publish/publish-portal-guide/
- Publisher API: https://central.sonatype.org/publish/publish-portal-api/
