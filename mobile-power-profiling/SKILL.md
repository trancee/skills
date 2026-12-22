---
name: mobile-power-profiling
description: "Profiles mobile power. Use for battery drain, Apple Instruments Power Profiler or Performance Trace, Android ODPM rails, and matched A/B energy tests. Don't use for battery health or desktop power."
compatibility: "Apple capture requires a physical iOS/iPadOS 26+ device and compatible Xcode/Instruments on a Mac; detached recording requires approved Developer Mode. Android ODPM requires supported physical hardware (documented Pixel 6+) and Studio Hedgehog+. Comparison CLI: Python 3.10+, stdlib only."
metadata:
  category: "testing-quality"
  author: "Philipp Grosswiler"
  tags: "performance-measurement"
  source: "https://developer.apple.com/documentation/xcode/measuring-your-app-s-power-use-with-power-profiler; https://developer.android.com/studio/profile/power-profiler"
  sourceVersion: "Apple Xcode 26 Power Profiler and WWDC25 session 226; Xcode 27.3 charging-lane change; Android Studio ODPM guide and A/B article 2024-04-17"
  createdBy: "github-copilot/gpt-6.1-sol"
  createdAt: "2026-11-07T19:45:15+01:00"
  updatedBy: "github-copilot/gpt-6.2-sol"
  updatedAt: "2026-12-22T19:03:24+01:00"
---

# Mobile power profiling

## Purpose

Diagnose mobile power symptoms and compare completed workloads using the same measurement boundary, workload and device.

## Prerequisites

Use a physical device: iOS/iPadOS 26+ with compatible Xcode/Instruments on a Mac and owner-approved Developer Mode for detached capture, or supported Android ODPM hardware (documented Pixel 6+) with Android Studio Hedgehog+. Resolve bundled resources from the activated package; the comparison helper needs Python 3.10+.

## Limitations

Apple system battery drain is a fraction of battery energy per hour; its app subsystem impact is relative, not app watts. Android ODPM rails and battery-gauge readings are device-level, not per-app attribution. Compare platforms separately. Without an eligible device or signal, report what is unavailable; the CLI neither parses native traces nor recovers missing data or proves causality/significance.

## Step 1: Define the question and measurement boundary

1. RECORD the symptom or implementation comparison, app/build, physical device/model/OS, tool version, workload, foreground/background state and evidence already available. Separate the capture device from the analysis host.
2. iOS/iPadOS -> READ [Power Profiler and Performance Trace](references/ios-power-profiler.md). Android -> READ [Android ODPM capture](references/android.md).
3. RECORD the chosen metric, unit and attribution. Select app/process explicitly where the tool supports app impact.
4. READ [references/sources.md](references/sources.md) when reconciling the five source articles, old UI instructions, version eligibility or broad battery-saving claims. Primary platform documentation governs; numeric demonstrations are not universal thresholds.
5. Confirm the exact device, app and capture scope with its owner before changing debugging settings, starting device/elevated capture or restarting the app. Have the owner handle Developer Mode and on-device confirmation. Keep source recordings private and analyze locally; share only the approved trace contents with the approved recipient.

DONE: the supported capture route, required signal, units, device/app identity and attribution limits are explicit. No eligible tool/device -> name that prerequisite and complete reachable analysis, not simulated measurement.

## Step 2: Plan and capture comparable evidence

1. COPY [assets/experiment.md](assets/experiment.md) and READ [references/comparison.md](references/comparison.md) before a baseline/candidate experiment. Define A/B, one implementation difference, repetitions/order, exclusion criteria and functional/latency guardrails.
2. Define a complete workload ROI and relevant deferred/radio-tail cost. Match device, builds/instrumentation mode, app/data/cache state, brightness, network, charging/pairing and thermal/background conditions. Treat differing completion durations as a power-versus-energy question, not an excuse to omit unfinished work.
3. Follow the platform reference for recording. On Apple, charging invalidates the battery-drain rate and Xcode pairing changes sleep behavior; use unplugged detached collection when measuring real-world battery drain and sleep. On Android, inspect supported rails and profileable low-overhead collection rather than assuming the selected app owns all rail activity.
4. Preserve raw traces, start/stop markers and ROI timestamps/clock. Check target lanes/sources, coverage, charging state, loss/missing samples and measurement granularity before reducing readings. File existence or a zero lane is not capture success.

DONE: each usable recording contains the required signal and completed scenario under documented conditions; rejected or unavailable recordings have an explicit reason.

## Step 3: Diagnose and compare

1. Correlate the high-power interval with CPU stacks/scheduling, render/display work, requests/radio behavior or background tasks. Prioritize the evidenced subsystem; power correlation alone does not identify a function, lock owner or causal defect.
2. Apply one justified change, then recapture the original scenario. Check other subsystem costs, duration/energy and behavior guardrails; lazy loading, caching, batching or media changes are candidates only when workload evidence and product requirements support them.
3. For homogeneous, already-reduced ROI readings, READ the CSV contract in `references/comparison.md`, COPY [assets/readings.csv](assets/readings.csv), populate real A/B pairs with trace provenance, and run the comparison helper.
4. Inspect pairwise deltas/spread and the ratio-of-means relative change. Negative delta means lower B; a zero baseline produces an undefined relative change (`null`). Mixed/noisy outcomes need additional matched captures, not a claimed significant win.
5. Android trace SQL beyond the Studio summaries -> use the separately available `perfetto` skill after verifying captured power sources/schema. Apple `.aar`/`.atrc` artifacts remain Instruments inputs, not Perfetto traces.

DONE: a reproducible result is tied to the same metric/device/ROI, individual captures, uncertainty and relevant code/workload evidence; improvement claims stay within that boundary.

## Step 4: Report and verify the final path

1. COPY [assets/findings.md](assets/findings.md) or use its fields in a concise response. Separate observation, interpretation and next experiment. Name actual rails/lane, units, build/device, repetitions, exclusions and provenance.
2. Instrumentation/optimization changes -> exercise the changed app path and repeat measurement on the intended device. Comparison-tool changes -> run the real CLI with known paired values, a zero baseline and mismatched/invalid input; verify computed deltas and meaningful failure exits.
3. Close owned profiler/recording/query sessions and remove disposable smoke outputs. Preserve user traces and requested results. State unavailable platform, device, UI and production-monitoring paths explicitly.

## Available Scripts

Finn code mode: if `run_script` lists `bash`, set `code` to `bash(command=...)` with the shell example and its required working directory. Otherwise use the CLI directly. Stop on denial.

| Script | Command from the skill root | Result |
| --- | --- | --- |
| `scripts/compare-runs.py` | `python3 scripts/compare-runs.py /path/to/readings.csv` | Descriptive JSON for at least two complete matched pairs; use `-` for CSV on stdin. Exit 2 on invalid input. |

## Examples

Illustrative CLI input, not a measured result:

```csv
pair,variant,device,scenario,metric,unit,duration_s,value
1,A,pixel-test,open-feed,selected-rails,mW,10,100
1,B,pixel-test,open-feed,selected-rails,mW,10,90
2,A,pixel-test,open-feed,selected-rails,mW,10,110
2,B,pixel-test,open-feed,selected-rails,mW,10,100
```

The pair deltas are both −10 mW, with means of 105 mW (A) and 95 mW (B), about −9.52% relative to A. This is a descriptive reading comparison, not a battery-life estimate.

## Troubleshooting

- Apple battery-drain rate is unavailable or zero while charging -> exclude that system metric and recapture unplugged, or report the limitation. Neither display means the workload used no energy.
- Apple app-impact lanes missing -> check app/process selection, monitored-app eligibility, device OS and collection mode; All Processes is system-only.
- Android rails absent -> inspect physical hardware/source support; gauge data can supply a different device-level observation, not invented app power.
- Background issue disappears while paired -> use detached recording and preserve the field scenario and connection state.
- Comparison exits 2 -> fix the reported header, pair/context, numeric or unit contract; separate heterogeneous datasets instead of coercing them.
- Apparent improvement lacks corroboration -> inspect other subsystems, ROI completion, noise and trace coverage; report a bounded observation and distinguishing experiment.
