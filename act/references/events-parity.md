# Events, services and GitHub parity

## Payloads

`-e file.json` supplies `github.event`. Start from a sanitized real event when the workflow reads many fields. The helper writes minimal ones:

```bash
python3 scripts/make-event.py push --ref refs/tags/v1.2.3 > local-event.json
python3 scripts/make-event.py pull_request --head-ref feature --base-ref main > local-event.json
```

The pull request payload contains only `head.ref` and `base.ref`. Add the number, SHA, action, repository or sender if an expression uses them. Dispatch inputs stay strings, including `false`.

To skip a **job** locally, use `if: ${{ !github.event.act }}` and a payload with `act: true`. To skip a **step**, use `if: ${{ !env.ACT }}`; `env` is not available in a job-level `if`. A skip is a difference from GitHub, not a test of the skipped part.

## Checkout and actions

- By default, `actions/checkout` is replaced by a copy of your working tree, so uncommitted changes are tested. `--no-skip-checkout` fetches the remote code instead.
- `--local-repository owner/repo@ref=folder` substitutes a local copy of an action. Record it as a difference.

## Artifacts and cache

- Without `--artifact-server-path DIR`, artifact actions fail because their runtime URL is missing. Containers and remote engines may also need `--artifact-server-addr`.
- Downloads across runs, workflows or repositories are not supported.
- The cache server is separate. `--no-cache-server` turns it off.

## What act does not reproduce

act's [unsupported list](https://nektosact.com/not_supported.html) is older than the binary, so check the source when one item matters. It names:

- `concurrency`, `run-name`, and job-level `permissions`, `environment`, `timeout-minutes` and `continue-on-error`, all ignored
- an incomplete `github` context, and incomplete cancellation
- no OIDC token URL
- step summaries, problem matchers and annotations, which are not processed

Valid YAML does not mean that act implements the feature. Do not remove a feature from a production workflow to make act pass.

A personal access token passed to act is not limited by the job's `permissions`. Local secrets also ignore environment approval rules. For GitHub Enterprise, add `--github-instance HOST`.

If a run passes locally but fails on GitHub, compare the event fields, image tools, token scope and checkout before you change application code.
