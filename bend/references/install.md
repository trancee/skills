# Installation

Baseline: [Bend v2.0.41](https://github.com/bendlang/bend/releases/tag/v2.0.41), commit `4196f030447ad669a56a6fefa061203d8d0c1d5b`.

## Hosts and compilers

- Official archives cover Linux/glibc and macOS, each arm64 or x64. On Windows, install and build inside WSL. The installer rejects native Windows shells and Termux/bionic.
- CPU native builds need clang 14+. GPU builds need LLVM clang 19+ or Apple clang 17+, plus CUDA 12/13 on Linux or Metal on macOS.
- Bend tries the executable in `CC`, then `clang` and versioned clang names. `CC` names one executable and cannot hold flags. If an SDK's clang lacks C headers, use `CC=/path/to/clang bend main.bend -o app`.

## Pinned release

Take the archive name and SHA-256 for the exact tag, OS and architecture from the release. For Linux x64:

```bash
curl --proto '=https' --proto-redir '=https' --tlsv1.2 -fL \
  https://github.com/bendlang/bend/releases/download/v2.0.41/bend-2.0.41-linux-x64.tar.gz \
  -o bend-2.0.41-linux-x64.tar.gz &&
printf '%s  %s\n' \
  dd76436bd4f9fca944ca3a9afe5c4bfeb1d0049ec82186f174da470ffb73e25b \
  bend-2.0.41-linux-x64.tar.gz | sha256sum -c - &&
tar -xzf bend-2.0.41-linux-x64.tar.gz &&
./bend/bin/bend version
```

Keep the whole `bend/` directory. The executable needs its siblings `bend2/base.bend`, the effect files and `guide/`, so moving only `bin/bend` breaks it.

Homebrew (`brew install bendlang/bend/bend`) and Nix (`nix profile install github:bendlang/bend`) also work, but they choose the version.

## BendTT kernel

The release ships `bend2/bendtt.lean`, **not** a built kernel. The first `--verdict` builds it and needs Lean **4.34.0** with `leanc`, even if a newer Lean is installed:

```bash
elan toolchain install leanprover/lean4:v4.34.0
bend PROOF.bend --verdict
```

- Bend looks in `~/.elan/toolchains/leanprover--lean4---v4.34.0/bin`, then on PATH. It ignores a custom `ELAN_HOME`, so put that toolchain on PATH. Do not change another Lean project's pin.
- The kernel is cached in `~/.bend/bendtt/<hash>/bendtt`, under HOME rather than `BEND_HOME`.
- `BENDTT` overrides the build and the version selection. Bend runs whatever it names, so point it only at a kernel built from the matching source.
- If Lean cannot be installed, `--check-only` still gives the weaker Bend checker result. Label it as that. It cannot be combined with `--verdict`.

## Updates and telemetry

- Once a day, `bend` normally sends its version, OS and CPU type to bend-lang.com to check for updates. `BEND_NO_TELEMETRY=1` stops that, but not package downloads or publication.
- `bend update` runs the upstream installer. For a pinned archive, repeat the checksum procedure instead.
- Rebuild custom effects after every upgrade; the foreign ABI is not stable.

Sources: [README](https://github.com/bendlang/bend/blob/v2.0.41/README.md), [compiler selection](https://github.com/bendlang/bend/blob/v2.0.41/bend2/main.ts), [kernel build](https://github.com/bendlang/bend/blob/v2.0.41/bend2/safe.ts).
