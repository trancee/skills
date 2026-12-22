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
  updatedBy: "github-copilot/gpt-6.2-sol"
  updatedAt: "2026-12-22T18:48:56+01:00"
---

# Perfetto

## Purpose

Collect and query client-side traces for a specific performance question; require signal and interval evidence before attributing cost.

## Prerequisites

For analysis, use an existing trace and a compatible Trace Processor; download wrappers need Python 3 and first-run network access. System capture needs Android/adb or Linux with permitted tracefs/perf access. The C++ probe needs the SDK, CMake and a C++17 compiler. Resolve assets from the activated skill root; binaries and device connections are not bundled.

## Limitations

Built-in system probes cover Android/Linux, not native macOS/Windows capture; desktop SDK, UI and analysis support are separate. Missing sources cannot be recovered by SQL, and correlation alone cannot establish a cause. Perfetto is not a distributed tracing service.

## 1. Select the signal and boundary

1. RECORD the question, target process/thread, scenario, device/OS, time interval, existing trace path, and tool version. Separate the capture target from the analysis host. Preserve originals and capture configuration.
2. Existing trace -> READ [references/analysis.md](references/analysis.md). Discover the recorded signals (scheduler, samples, heap graph, FrameTimeline) before selecting an analysis.
3. New Android/Linux/Chrome capture -> READ [references/recording.md](references/recording.md). Choose only required sources and a bounded reproduction window. Obtain authorization before elevated capture, app restarts, heap dumps, or changes to device/security settings; traces can contain personal data, paths, arguments, and object contents.
4. In-app events -> READ [references/instrumentation.md](references/instrumentation.md). Prefer existing Android Trace/ATrace annotations where sufficient, C++ TrackEvents for portable application instrumentation, custom sources only for data that needs them.
5. Tool acquisition or Perfetto source changes -> READ [references/tools.md](references/tools.md). Match syntax to actual `--version`/`--help`: the v60.0 baseline does not imply the same capabilities in an Android system binary or an independently versioned Python package.

DONE: the required evidence, supported capture route, tool version, and sensitive/privileged boundaries are explicit.

## 2. Acquire or record usable data

1. ANALYSIS-ONLY -> leave the device unchanged. Load the supplied trace locally. Do not upload/share traces or enable network symbol retrieval without authorization.
2. CAPTURE -> copy/adapt [assets/system-trace.pbtxt](assets/system-trace.pbtxt) only for scheduler/process context. It does not record app slices, function samples, heap allocations, or Android frames. Configure those sources deliberately for those questions.
3. INSTRUMENTATION -> use [assets/CMakeLists.txt](assets/CMakeLists.txt) and [assets/track-event-smoke.cc](assets/track-event-smoke.cc) as an in-process integration probe against the selected external SDK. This probe records nested slices/counters, not system CPU time.
4. Preserve source/SDK pin, output path, recording start/stop conditions, config, and scenario markers. Finish the workload's event scopes before flushing/stopping. Retrieve the completed file before parsing it.

DONE: a real trace imports successfully and contains the target event type in the required interval, or the exact unavailable source/permission is reported; file existence alone is not capture success.

## 3. Establish coverage, then investigate

1. Load a large trace once into an owned warm session. Keep RPC local; use only the session created for this task and stop it when done. For one question, a single CLI query is sufficient.
2. RUN [assets/trace-health.sql](assets/trace-health.sql). Check time bounds, signal counts, parser errors and loss, including ring-buffer overwrite/discard counters marked `info`. Empty tables or absent statistics are not proof that the workload had no activity or no data loss.
3. DISCOVER tables, exact columns, and stdlib module documentation in the running processor before composing domain queries. Prefer stdlib objects over copied, potentially stale joins.
4. ATTRIBUTE using `utid`/`upid`; retain pid/tid and names for reporting. Use nanoseconds in the trace's clock, explicit unit conversion, and a declared region of interest. Exclude or deliberately clip unfinished intervals (`dur = -1`); distinguish instant events (`dur = 0`).
5. CPU question -> run/adapt [assets/top-cpu.sql](assets/top-cpu.sql); it clips complete on-CPU intervals to the selected window and excludes idle threads. For latency, inspect thread states and dependencies too: wall time is not CPU time. Nested slice duration sums are inclusive and can double-count work.
6. Android startup/jank/memory or sampled stacks -> follow the signal-specific routes in `references/analysis.md`. Compare like-for-like captures/builds; distinguish sampled allocations, retained managed objects, RSS, and sampled CPU stacks.
7. VERIFY the hypothesis against individual intervals/rows and the timeline. Correlation is not causal proof. Identify a distinguishing next experiment when scheduling, wakeup, lock-owner, symbol, or workload evidence is absent.

DONE: each finding has reproducible queries/row or interval evidence, units, target identity, and a stated coverage/confidence boundary.

## 4. Deliver and close

1. COPY [assets/findings.md](assets/findings.md) for a requested report, or use its fields in a short response. Separate observations, interpretations, and next experiments; cite exact SQL and timestamps rather than an unexplained metric.
2. Changes to instrumentation/config/analysis -> exercise the final path on a real trace. SDK probe expectations: one complete `SkillWork` with `Parse`/`Render` children, `QueueDepth` samples 3 then 0, and decoded `items=3`. Do not pin sleep durations or infer CPU work from the sleeps.
3. Stop owned recording/query sessions, close opened UI tabs, and remove disposable smoke outputs. Keep user traces and requested deliverables intact. Report unexercised device/platform paths explicitly.

## Examples

With the v60 Trace Processor and a local recording, run from the skill root:

```sh
trace_processor query --format csv -f assets/trace-health.sql /path/to/recording.pftrace
```

The query reports trace bounds and duration in ms, signal counts, and nonzero error/loss stats. If `sched` has zero rows, check the capture configuration before attempting CPU attribution; do not report idle CPUs from an empty source.

## Troubleshooting

- Missing/unknown table or column -> discover the installed schema/module; check the source was captured before revising SQL. Do not return an invented zero.
- No slices -> check category/ATrace app selection, SDK registration/backend, session lifetime and flush, then loss diagnostics.
- Partial scheduler data -> inspect ftrace availability/loss and process metadata; do not identify a blocker from a sleeping state alone.
- Large trace stalls in browser -> use native Trace Processor/local RPC, not an unapproved upload; bound query output and avoid repeated parsing.
- Native stacks lack names -> obtain matching Build-ID symbols and follow symbolization guidance in `references/tools.md`; mismatched builds are not valid substitutes.
- Capture denied -> report the required source and permission; use an authorized target or in-process capture rather than weakening host/device security globally.
