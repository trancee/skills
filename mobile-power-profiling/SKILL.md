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
  updatedBy: "github-copilot/claude-opus-5.6"
  updatedAt: "2027-01-01T16:29:27+01:00"
---

# Mobile power profiling

## Purpose

Capture usable power evidence on a physical phone or tablet, and compare builds without claiming more than the measurement supports.

## Prerequisites

Apple: iOS/iPadOS 26+ device, Xcode 26+ on a Mac, and Developer Mode for detached recording. Android: a device with ODPM rails (documented for Pixel 6 and later) and Android Studio Hedgehog or later. The comparison script needs Python 3.10+.

## Limitations

Apple app-impact scores are relative, not watts. Android rails and battery gauges measure the whole device, not one app. Never compare the two platforms with each other. Simulators and emulators give no power evidence; if no eligible device exists, name that prerequisite instead of substituting a CPU proxy.

## Route

- iPhone or iPad: read [Power Profiler and Performance Trace](references/ios-power-profiler.md).
- Android: read [ODPM capture](references/android.md).
- Before/after comparison: read [comparison](references/comparison.md) before recording, because run order and exclusion rules must be fixed in advance.
- SQL on an exported Android trace: use the `perfetto` skill. Its bundled config records scheduling, not power rails. Apple `.aar` and `.atrc` files open only in Instruments.

Ask the device owner before changing debugging settings, restarting the app or starting a capture. The owner handles Developer Mode, passcode and trust prompts. Traces can contain private data, so analyze them locally and share only with approval.

## Traps

- **Charging hides battery drain.** Instruments before Xcode 27.3 shows 0%/hr while on cable or MagSafe power; 27.3 shows the value as unavailable. Neither means no energy was used. For system power in Instruments, pair the device and record over Wi-Fi; for sleep, background work or field use, record detached on the device.
- **A USB cable prevents deep idle on Android.** On most devices the kernel USB driver [holds a wakelock](https://perfetto.dev/docs/data-sources/battery-counters), so the phone never fully suspends, even with the screen off. Unplug for any idle measurement; Wi-Fi debugging adds its own radio traffic.
- **Pairing changes the result on Apple devices.** Xcode keeps Apple silicon awake while paired, even over Wi-Fi. Use a detached recording for sleep or background questions.
- **App lanes missing on Apple.** "All Processes" records system power only. Process metrics need Launch or Attach recording.
- **Rails missing on Android.** API 29+ does not guarantee ODPM. Inspect the rails actually recorded.
- **Network cost cut short.** The radio stays powered after the response arrives. Include that tail, or report it as a separate window.
- **Lower power, longer run.** Average power can fall while total energy rises. Compare energy for the same completed work.
- **Power does not name a culprit.** A high rail or lane says when to look. Use CPU stacks, rendering or request data from the same interval to find the cause.

## Available Scripts

Finn code mode: if `run_script` lists `bash`, set `code` to `bash(command=...)` with the shell example and its required working directory. Otherwise use the CLI directly. Stop on denial.

| Script | Command from the skill root | Result |
| --- | --- | --- |
| `scripts/compare-runs.py` | `python3 scripts/compare-runs.py /path/to/readings.csv` | Descriptive JSON for at least two complete matched pairs; use `-` for CSV on stdin. Exit 2 on invalid input. |

## Example

Illustrative input for the script, not a measured result:

```csv
pair,variant,device,scenario,metric,unit,duration_s,value
1,A,pixel-test,open-feed,selected-rails,mW,10,100
1,B,pixel-test,open-feed,selected-rails,mW,10,90
2,A,pixel-test,open-feed,selected-rails,mW,10,110
2,B,pixel-test,open-feed,selected-rails,mW,10,100
```

Both pairs differ by −10 mW. The means are 105 mW (A) and 95 mW (B), so B is about 9.52% lower. That describes these rails in this window; it is not a battery-life estimate.
