# Tools, versions and source builds

Sources: [Trace Processor](https://perfetto.dev/docs/analysis/trace-processor), [CLI reference](https://perfetto.dev/docs/reference/trace-processor-cli), [releases](https://github.com/google/perfetto/releases), [build instructions](https://perfetto.dev/docs/contributing/build-instructions).

## Get a tool

```bash
curl -fLO https://get.perfetto.dev/trace_processor
python3 trace_processor --version
```

This file is a Python wrapper that downloads and caches the native binary on first use. For offline or pinned use, take the release archive, check its SHA-256 and run `trace_processor_shell`. The v60.0 `linux-amd64.zip` digest is `62c848fba22e66fb870e2832f697ba0a6a7ce91305b2b16454dadf20051d8e10`.

- From v60, Linux amd64 `trace_processor_shell` and `traceconv` need GLIBC 2.23, and the other binaries 2.17. Earlier releases needed 2.34 and fail on older distributions.
- There are no v58.0, v58.1 or v59.0 releases; use v58.2 and v59.1.
- [ui.perfetto.dev](https://ui.perfetto.dev) processes files in the browser. Its Share action uploads them.
- Perfetto has its own [AI skill](https://perfetto.dev/docs/getting-started/using-ai). Do not install it next to this one under the same name.

## Build from source

```bash
git clone --branch v60.0 --depth 1 https://github.com/google/perfetto.git perfetto-src
cd perfetto-src
tools/install-build-deps
tools/gn gen out/release --args='is_debug=false'
tools/ninja -C out/release trace_processor_shell tracebox
```

Add `--android`, `--ui`, `--linux-arm` or `--rust` to `install-build-deps` only for those targets. An Android build needs `target_os="android"` and a CPU in its own output directory. Edit `BUILD.gn`; `Android.bp` and the Bazel files are generated.

## Symbols, merging and export

- Symbols must come from the binary with the same Build ID as the captured one. A rebuild of the same source is not a substitute.
- `trace_processor bundle INPUT OUTPUT` with `--symbol-paths` symbolizes offline. Remote debuginfod lookup is opt-in (`--debuginfod`, v59.1+) and sends Build IDs to the server.
- Joining trace files with `cat` is not a merge. Use `trace_processor util merge` (v58.2+) and check [clock alignment](https://perfetto.dev/docs/analysis/merging-traces).
- `convert` changes the trace format. `export` writes parsed tables, which are tied to the processor version and cannot be loaded as a trace. `export sqlite` replaces the `.dump` shell command, removed in v59.1.
