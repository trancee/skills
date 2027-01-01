# Engine, images, config and state

## Install

Use `brew install act`, `winget install nektos.act`, `choco install act-cli` or `scoop install act`. For an exact version, take the archive and `checksums.txt` from the same [release tag](https://github.com/nektos/act/releases/tag/v0.2.99) and verify the SHA-256. Avoid the documented `curl | sudo bash` installer. Building 0.2.99 needs Go 1.26.11; trust that tag's `go.mod` over the README.

## Engine

act does not follow the current Docker context. Set the endpoint yourself:

```bash
export DOCKER_HOST="$(docker context inspect --format '{{.Endpoints.docker.Host}}')"
```

With a remote engine, bind-mount paths refer to the engine's host. Podman's API can work, but act's guide says that it is not officially supported.

## Images

- Map every `runs-on` label, including those from a matrix, with `-P label=image`. Otherwise the first run prompts for an image size, which blocks automation.
- The small Node images lack tools such as Python and compilers. `catthehacker/ubuntu:act-*` and `full-*` are third-party images and differ from GitHub's.
- A Linux image cannot act as macOS or Windows. Use `-P macos-latest=-self-hosted` on a real Mac. JavaScript actions then need Node on `PATH`.
- On arm64, use `--container-architecture linux/amd64` only when the job needs x86-64.
- From 0.2.99, act inspects the image for the requested platform and keeps Docker's `errorDetail`. In older versions, a local tag can match while the platform does not.

## Config precedence

act reads XDG `act/actrc`, then `~/.actrc`, then `.actrc` in the **directory where you run it**, then the command line. `-C` changes the project root but not where `.actrc` is looked up. Write one argument per line and no comments.

Default data files are `.env`, `.vars`, `.secrets` and `.input`. Keep credentials outside the workspace, because the workspace is copied into the job.

0.2.99 extends secret masking to structured log fields; older versions can leak there. Masking does not cover transformed values, artifacts or network requests. Redact `--verbose`, `--json` and `--bug-report` output before sharing it.

## State that hides problems

- The workspace copy respects `.gitignore`. A generated file can be missing for that reason. `--use-gitignore=false` copies it, and your private files too.
- `--bind` lets the job change your checkout. `--reuse` keeps containers, so a pass does not prove a clean setup.
- `--pull=false` keeps old images; `--rebuild=false` keeps old Docker actions.
- `--action-offline-mode` still downloads what is missing. It is not network isolation.

Sources: [runners](https://nektosact.com/usage/runners.html), [custom engine](https://nektosact.com/usage/custom_engine.html), [CLI source](https://github.com/nektos/act/blob/v0.2.99/cmd/root.go).
