# Artifacts, POM and signing

Sources: [requirements](https://central.sonatype.org/publish/requirements/), [GPG](https://central.sonatype.org/publish/requirements/gpg/).

## Files for each component

| File | `.asc` | `.md5` and `.sha1` |
|---|---|---|
| POM | required | required |
| Main artifact | required | required |
| `-sources.jar`, `-javadoc.jar` (not for `pom` packaging) | required | required |
| `.asc` files | no | not needed |
| Checksum files | not needed | no |

- `.sha256` and `.sha512` are optional.
- If there are no real sources or docs, a placeholder JAR with a README is accepted.
- The bundle is a ZIP or `tar.gz` of the Maven layout, up to 1 GB, **without** an enclosing directory. It can hold several components.
- In KMP and Android builds, every target is its own component and needs all files.
- Do not include `maven-metadata-local.xml`, `_remote.repositories`, settings files or keys.

## POM

Each module's generated POM needs:

- `name`, `description` and `url`
- a license with name and URL
- a developer
- `scm` with `connection`, `developerConnection` and `url`; the repository does not have to be public
- no unresolved `${...}` placeholders

A release version does not end in `-SNAPSHOT` and has never been published before.

## PGP

- Sign with the **primary** key. A key from another tool can have a separate signing subkey, which `gpg` prefers; Central does not accept its signatures.
- Upload the public key to `keyserver.ubuntu.com`, `keys.openpgp.org` or `pgp.mit.edu`. Central does not look elsewhere.
- An expired key can be extended. Upload it again afterwards.

```bash
gpg --list-keys --with-subkey-fingerprint
gpg --keyserver keyserver.ubuntu.com --send-keys "$FINGERPRINT"
gpg --verify demo-1.2.3.jar.asc demo-1.2.3.jar
```

A `sub` line marked `[S]` in the first output is a signing subkey. Sign and hash the final bytes; any rebuild needs new signatures and checksums.
