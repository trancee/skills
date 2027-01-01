# Record the evidence needed

Sources: [system tracing](https://perfetto.dev/docs/getting-started/system-tracing), [Linux cookbook](https://perfetto.dev/docs/getting-started/linux-cookbook), [config](https://perfetto.dev/docs/concepts/config), [buffers](https://perfetto.dev/docs/concepts/buffers).

## Buffers

- `DISCARD` keeps the start and drops new data when full. `RING_BUFFER` keeps the end. Choose by where the problem appears.
- Put high-rate ftrace and process metadata in separate buffers. Otherwise ftrace can push out the names needed for attribution.
- For long traces, use `write_into_file` with duration and file size limits.
- TraceBufferV2 is the service default from v60. It fixes late data loss after idle writers, and duplicate packets when the ring wraps. The **device's** service version decides this, not the host tool. Opt out per buffer with `buffer_type { v1 {} }`; V1 is due for removal in 27Q2.

## Android

```bash
adb devices -l
adb -s "$SERIAL" shell perfetto --query
adb -s "$SERIAL" shell perfetto --txt -c - \
  -o /data/misc/perfetto-traces/skill-scheduling.pftrace < system-trace.pbtxt
adb -s "$SERIAL" pull /data/misc/perfetto-traces/skill-scheduling.pftrace ./scheduling.pftrace
```

- Without `--txt`, `-c` expects a binary protobuf.
- Do not use `--txt-lossy` to get past unknown fields. The source can stay off without an error.
- To script app startup, use `--background-wait` (`-D`) if `--help` lists it. It returns only after the sources have started, and prints the PID to stop later. Killing it hard or unplugging can lose buffered data.
- [record_android_trace](https://github.com/google/perfetto/blob/v60.0/tools/record_android_trace) captures, pulls and opens the UI. Its flags differ from the on-device `perfetto` flags.

## Linux and Chrome

```bash
./tracebox --txt -c system-trace.pbtxt -o scheduling.pftrace
```

ftrace and perf may need an approved privileged run. Do not change tracefs ownership or lower `perf_event_paranoid` or `kptr_restrict` as routine setup. Linux usually lacks Android's `blocked_function` data; the Linux cookbook has a recipe. For Chrome, use the UI's recording page.

## Profiling sources

| Question | Source | Limit |
|---|---|---|
| CPU functions | [`linux.perf`](https://perfetto.dev/docs/getting-started/cpu-profiling) plus matching symbols | Statistical samples, not every call |
| Native allocations | [heapprofd](https://perfetto.dev/docs/data-sources/native-heap-profiler) | Sampled; the app must be profileable or debuggable on user builds |
| Java objects | [ART heap graph](https://perfetto.dev/docs/data-sources/java-heap-profiler) | A snapshot that pauses the app; no allocation history |
| Late frames | [FrameTimeline](https://perfetto.dev/docs/data-sources/frametimeline) | Needs a supported Android version |

A trace file on disk does not prove that each source started. Run `trace-health.sql` on it.
