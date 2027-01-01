# Publishing routes

Use one route per publication. Two at once create duplicate deployments.

| Project | Route |
|---|---|
| Maven | Official Central Publishing Maven Plugin |
| Gradle | A community plugin or JReleaser. Sonatype has no official Gradle plugin. |
| Own tooling | Publisher API |
| Plugin that only knows OSSRH | OSSRH Staging API, as a temporary bridge |
| `-SNAPSHOT` versions | Snapshot repository |

## Maven

```xml
<plugin>
  <groupId>org.sonatype.central</groupId>
  <artifactId>central-publishing-maven-plugin</artifactId>
  <version>0.12.0</version>
  <extensions>true</extensions>
  <configuration>
    <publishingServerId>central</publishingServerId>
  </configuration>
</plugin>
```

The `central` server in `settings.xml` holds the Portal token. Signing needs `maven-gpg-plugin`, and sources and javadoc their own plugins. `mvn deploy` uploads.

- Defaults: `autoPublish=false` and `waitUntil=validated`, so nothing is published. `waitUntil=published` needs `autoPublish=true`. `waitMaxTime` is at least 1800 seconds.
- `skipUpload=true` (0.12.0+) builds `target/central-publishing/central-bundle.zip` and stops, also for snapshots.
- `skipPublishing=true` leaves the module out, so that module has no bundle. Since 0.9.0 it works per module.
- `ignorePublishedComponents=true` leaves out modules that are already published, for example after a partly repeated reactor release.
- 0.7.0 added snapshots. 0.5.0 removed the username and password settings.
- Maven 3.10.0 needs 0.12.0. Maven 4.x [does not work](https://github.com/sonatype-nexus-community/central-publishing-maven-plugin/issues/7).

Source: [Maven plugin](https://central.sonatype.org/publish/publish-portal-maven/).

## Gradle

The [vanniktech plugin](https://vanniktech.github.io/gradle-maven-publish-plugin/central/) publishes sources and a javadoc JAR by default:

```kotlin
mavenPublishing {
    publishToMavenCentral()
    signAllPublications()
}
```

- `publishToMavenCentral` uploads and waits for a manual publish. `publishAndReleaseToMavenCentral`, `automaticRelease = true` and `mavenCentralAutomaticPublishing=true` **publish at once**. Look for them before running any task.
- CI variables: `ORG_GRADLE_PROJECT_mavenCentralUsername`, `..._mavenCentralPassword`, `..._signingInMemoryKey`, and if needed `..._signingInMemoryKeyId` and `..._signingInMemoryKeyPassword`.
- 0.34.0 removed OSSRH and `SonatypeHost`.
- 0.36.0 needs JDK 17, Gradle 9.0, AGP 8.13 and KGP 2.2, and drops Dokka v1. `validateDeployment` is now the enum `DeploymentValidation`. Older builds must stay on an earlier version.
- 0.37.0 publishes only MD5 and SHA-1, and no checksums of signatures. This is valid.

## Publisher API

The header is `Authorization: Bearer <base64 of username:password>` with the Portal token. Base64 is not encryption; keep it out of logs. `UserToken` instead of `Bearer` still works but may be removed.

| Action | Request, under `https://central.sonatype.com` |
|---|---|
| Upload | `POST /api/v1/publisher/upload?name=...&publishingType=USER_MANAGED`, multipart part `bundle`; returns 201 and the deployment ID |
| Status | `POST /api/v1/publisher/status?id=<id>` (not GET) |
| Publish | `POST /api/v1/publisher/deployment/<id>`; returns 204 |
| Drop | `DELETE /api/v1/publisher/deployment/<id>`; returns 204 |

States: `PENDING`, `VALIDATING`, `VALIDATED`, `PUBLISHING`, `PUBLISHED`, `FAILED`. `AUTOMATIC` publishes as soon as validation passes. The API can also serve a validated deployment for a test build before you publish it.

Source: [Publisher API](https://central.sonatype.org/publish/publish-portal-api/).

## OSSRH Staging API

Base URL: `https://ossrh-staging-api.central.sonatype.com`. It needs a Portal token.

- Plugins made for Nexus 2 staging use `.../service/local/` as the Nexus URL. Closing the repository uploads it to the Portal.
- Gradle `maven-publish` and `maven-deploy-plugin` never close it. After the upload, send this **from the same IP address**:

```text
POST /manual/upload/defaultRepository/<namespace>
```

- From another IP address, such as a second CI job, find the key and use it:

```text
GET  /manual/search/repositories?ip=any&profile_id=<namespace>
POST /manual/upload/repository/<key>
```

- A failed build leaves a half-filled repository that affects the next run. Remove it with `DELETE /manual/drop/repository/<key>`.

Source: [OSSRH Staging API](https://central.sonatype.org/publish/publish-portal-ossrh-staging-api/).

## Snapshots

Publish to `https://central.sonatype.com/repository/maven-snapshots/` after enabling snapshots for the namespace. They are not validated, and are deleted after 90 days. A working snapshot says nothing about signatures, POM or release rights. Source: [snapshots](https://central.sonatype.org/publish/publish-portal-snapshots/).

## Limits

File count, size and number of releases are counted per **organization** and calendar month, over all its namespaces. Check Publishing → Usage Center instead of quoting numbers. Do not retry a limit rejection. Ask Central Support about exemptions or a planned burst. Source: [limits](https://central.sonatype.org/publish/maven-central-publishing-limits/).
