# Instrument applications with TrackEvents

Sources: [Tracing SDK](https://perfetto.dev/docs/instrumentation/tracing-sdk), [TrackEvents](https://perfetto.dev/docs/instrumentation/track-events), [Android ATrace](https://perfetto.dev/docs/getting-started/atrace), [v60.0 example](https://github.com/google/perfetto/blob/v60.0/examples/sdk/example.cc).

## Choose the integration

- Android only: `android.os.Trace` or NDK `ATrace_*` is usually enough. Begin and end on the same thread. The capture config must also enable the app's package.
- Portable C++: use the two-file SDK (`perfetto.h` and `perfetto.cc`), both from the same release. It needs C++17.
- In-process backend: no privileges needed, but it holds no scheduler data.
- System backend: needs a running `traced`. From v60, `StartBlocking()` and `SetOnStartCallback()` need the tracing service of Android 11 or later. An in-process test does not exercise this backend.
- Rust has a [separate SDK](https://perfetto.dev/docs/getting-started/rust-sdk).

## Check an SDK with the bundled probe

Extract `perfetto-cpp-sdk-src.zip` from the chosen [release](https://github.com/google/perfetto/releases/tag/v60.0). Copy `assets/CMakeLists.txt` and `assets/track-event-smoke.cc` to `probe/`:

```bash
cmake -S probe -B probe-build \
  -DPERFETTO_SDK_DIR="$PERFETTO_SDK_DIR" -DCMAKE_BUILD_TYPE=Release
cmake --build probe-build --parallel 2
./probe-build/perfetto-skill-probe demo.pftrace
```

The probe overwrites the output file. Expect one complete `SkillWork` slice with children `Parse` and `Render` on the same track, `items=3` on `Parse`, and `QueueDepth` samples 3 then 0. Its sleeps only make the slices visible; they are not CPU work.

## Rules that fail silently

- Put `PERFETTO_TRACK_EVENT_STATIC_STORAGE()` in exactly one source file. Initialize `Tracing` and register `TrackEvent` before recording.
- To record only some categories, disable `*` and enable exact names in `TrackEventConfig`. Exact names win over the wildcard.
- Manual begin and end calls share one stack per track. Work that crosses threads needs an explicit track.
- Use `perfetto::DynamicString{...}` for names built at run time. `StaticString` on a reused buffer corrupts names without an error.
- The event lambda can run once per active session, so it must have no side effects.
- End all scopes, flush, stop, then read. Open scopes appear as `dur = -1`.
- For long sessions, pass a file descriptor to `Setup(config, fd)` so the trace does not fill memory.
- v58.2 renames the C SDK macro `PERFETTO_SHLIB_SDK_IMPLEMENTATION` to `PERFETTO_SDK_SHLIB_IMPLEMENTATION` and removes `PERFETTO_SDK_DISABLE_SHLIB_EXPORT`.
