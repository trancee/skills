# Account and namespace

Sources: [registration](https://central.sonatype.org/register/central-portal/), [namespaces](https://central.sonatype.org/register/namespace/).

## Account

- Sign in with Google, GitHub, or a username and password. Social login gives Sonatype the account's email address.
- The username cannot be changed. Losing both the username and the email address can make the account unrecoverable.

## Choose a namespace

A namespace covers its own `groupId` and everything below it: `com.example` allows `com.example.library`, but not `com.examples`. Hyphens are allowed.

- GitHub login verifies `io.github.<username>` automatically.
- An owned domain is verified by DNS.
- Other code-host names (`io.github`, `io.gitlab`, `io.gitee`, `io.bitbucket`) are verified with a repository.

## Domain proof

1. Add the namespace and copy the verification key.
2. Put the key in a TXT record on the **exact** domain: `com.example` needs `example.com`, not a subdomain such as `_central.example.com`.
3. Check the result. Some DNS forms append the domain to what you type:

```bash
dig +short TXT example.com
```

4. Click Verify only when the key appears. An earlier attempt can cache NXDOMAIN until its TTL ends. Do not create a new key in that case; wait.

## Code-host proof

Create a temporary **public** repository named exactly like the verification key, under the account in the namespace. It can be deleted after verification.

## Existing names and organizations

- OSSRH namespaces were moved to the Portal. If one is missing, check that you use the right account, then follow the [OSSRH guidance](https://central.sonatype.org/pages/ossrh-eol/). Do not register a similar name or change the `groupId`.
- A user without a namespace cannot join an organization alone; an administrator must invite them. Keep at least two administrators.
- Manage people through Organizations. "View Users" in the namespace menu is no longer supported.
