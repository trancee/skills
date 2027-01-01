# CI and troubleshooting

## Credentials

- The Portal shows a user token once. It is a generated username and password, not the login. Store both parts in the secret store and note the expiry date.
- Pass them through environment variables or injected properties. Keep them out of `gradle.properties` in the repository, command arguments, build scans and configuration-cache reports.
- Import the PGP key into a temporary keyring, or sign in memory. Remove the keyring also when the job fails.
- Run the pipeline once with fake marker values, and search logs, reports and the bundle for them.

## Release pipeline

1. Build and test a protected tag.
2. Upload as `USER_MANAGED` and wait for `VALIDATED`.
3. Require approval through a protected environment.
4. Publish by the deployment ID from step 2, without a rebuild.
5. Wait for `PUBLISHED`, then resolve the artifact from Maven Central in a clean cache. This can lag behind the status.

## Failures

| Symptom | Cause and fix |
|---|---|
| 401 | OSSRH token, expired token, or wrong Base64. A trailing newline in a CI secret also causes it. |
| 403 | The account has no rights for that namespace. A new token does not help. |
| `Bundle has content that does NOT have a .pom file` with Maven 3.10.0 | Update the official plugin to 0.12.0. Do not edit the bundle by hand. |
| Invalid signature | The key is not on a supported keyserver, was signed by a subkey, or the file changed after signing. |
| Missing POM fields, sources or javadoc | Often only one module or KMP target. Look at its generated POM and files. |
| Upload succeeded but nothing is in the Portal | The staging API needs its [manual upload call](publishing-routes.md#ossrh-staging-api). |
| Timeout after upload | Query the status by ID. A second upload can create a duplicate. |
| `FAILED` | Read the errors by ID, fix the source and upload a new deployment. Do not drop the failed one if you need Central Support. |
| Version already exists | Publish a new version. |
| Wrong content published | It cannot be removed. Publish a fixed version and tell users. |
