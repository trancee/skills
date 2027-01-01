---
name: perfetto
description: "Records and analyzes Perfetto traces. Use for Android/Linux/Chrome capture, PerfettoSQL scheduling, slices, startup/jank/memory, C++ TrackEvent or tool builds. Don't use for distributed tracing."
compatibility: "Trace Processor prebuilts support common desktop platforms; download wrappers require Python 3 and first-run network access. System capture needs Android/adb or Linux with permitted tracefs/perf access. SDK example needs CMake and a C++17 compiler."
metadata:
  category: "testing-quality"
  author: "Philipp Grosswiler"
  tags: "performance-measurement"
  source: "https://perfetto.dev/docs/"
  sourceVersion: "google/perfetto v60.0@94182a3dcb832f85f16f14f5788e9e93e4b5425e; v60 release notes, trace config proto, and published asset digests"
  createdBy: "github-copilot/gpt-6.1-sol"
  createdAt: "2026-11-04T20:10:10+01:00"
  updatedBy: "github-copilot/claude-opus-5.6"
  updatedAt: "2027-01-01T15:59:55+01:00"
---

# Perfetto

## Purpose

Record and query client-side traces, and check that the trace holds the needed signal before blaming anything for a cost.

## Prerequisites

Trace Processor for analysis; its download wrapper needs Python 3 and network access on first run. Capture needs Android with adb, or Linux with tracefs or perf access. The C++ probe needs the SDK, CMake and a C++17 compiler.

## Limitations

System capture covers Android and Linux, not native macOS or Windows. SQL cannot recover a source that was not recorded. Correlation on a timeline does not prove a cause. Perfetto is not a distributed tracing service.

## Route

- Query an existing trace: [analysis](references/analysis.md).
- Record on Android, Linux or Chrome: [recording](references/recording.md).
- Add events to C++ or Android code: [instrumentation](references/instrumentation.md).
- Get, pin or build tools, symbolize or merge: [tools](references/tools.md).

Traces can contain names, paths, arguments and heap contents. Ask before elevated capture, heap dumps or app restarts, and before uploading a trace or enabling remote symbol servers.

## Traps

- **Version mismatch.** The host tool, the device's `perfetto` binary and the Python package have separate versions. Check `--version` or `--help` on the one you use.
- **Output cut for agents (v59.1+).** When stdout is not a terminal and variables such as `CLAUDECODE` or `AI_AGENT` are set, `trace_processor` prints Markdown with row, byte and cell limits. Pass `--format csv` for complete output, or `--no-agent`.
- **Empty table.** Zero rows can mean the source was never recorded. Check the capture config before reporting "no activity".
- **Hidden loss.** Overwritten ring-buffer chunks are stats with severity `info`, so a filter on `data_loss` misses them. [assets/trace-health.sql](assets/trace-health.sql) includes them.
- **Double counting.** Slice `dur` is wall time and includes children and time off the CPU. Do not add parents to children, and do not call it CPU time. Use [assets/top-cpu.sql](assets/top-cpu.sql) for CPU time.
- **Unfinished rows.** `dur = -1` means the interval never closed. `dur = 0` is an instant event.
- **Reused ids.** Group by `utid` and `upid`, not `tid`, `pid` or names.

[assets/system-trace.pbtxt](assets/system-trace.pbtxt) records only scheduling and process names for five seconds. App slices, CPU samples, heaps and frames need their own sources.

## Example

Start every analysis with the health query:

```sh
trace_processor query --format csv -f assets/trace-health.sql /path/to/recording.pftrace
```

It reports trace bounds, duration in ms, row counts per signal, and nonzero error and loss stats. Cite the query and the row ids or timestamps behind each finding.
