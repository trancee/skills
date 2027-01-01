# iOS and iPadOS Power Profiler

Sources: [Power Profiler](https://developer.apple.com/documentation/xcode/measuring-your-app-s-power-use-with-power-profiler), [WWDC25 session 226](https://developer.apple.com/videos/play/wwdc2025/226/), release notes for [Xcode 26](https://developer.apple.com/documentation/xcode-release-notes/xcode-26-release-notes), [26.4](https://developer.apple.com/documentation/xcode-release-notes/xcode-26_4-release-notes) and [27.3](https://developer.apple.com/documentation/xcode-release-notes/xcode-27_3-release-notes).

## Version boundaries

- Power Profiler needs Xcode 26+ and iOS/iPadOS 26+. Xcode 26 needs macOS Sequoia 15.6+; newer Xcode versions may need a newer macOS.
- Xcode 26.4: an on-device Power Profiler trace also shows CPU activity by core.
- Xcode 27.3: battery drain reads as unavailable on external power. Earlier versions show 0%/hr.

## Connected recording

1. Choose Product > Profile, then the Blank template, and add Power Profiler. Product > Profile uses the scheme's Profile configuration, so note its optimization level.
2. Pick the device and the app or extension, and record with **Launch** or **Attach**. All Processes gives system power only.
3. Run the scenario, stop, and select the same interval in every recording. Check charging, thermal state, brightness and sleep/wake in that interval.

Add a CPU profiler only when needed, and keep the instrument set the same across compared runs.

## Detached recording

Use this for battery drain, sleep, background work and field conditions.

1. The owner enables Developer Mode: Settings > Privacy & Security > Developer Mode. The setting appears after the device has been paired with a Mac, and it needs a restart and passcode.
2. In Settings > Developer > Performance Trace, turn it on, set Tracing Mode to **Power Profiler**, and select the app under Monitored Apps. Only apps installed by Xcode, TestFlight or enterprise distribution are supported, not ordinary App Store installs.
3. In Control Center, tap Add (+), then Add a Control, then Performance Trace. Older guides point to Settings > Control Center.
4. Unplug, disconnect from Xcode, tap the control to start, run the scenario, and tap again to stop. The limit is 10 hours.
5. Share the trace from Settings > Developer > Performance Trace. On the Mac, expand the `.aar` in Finder to get an `.atrc`, and open that in Instruments.

On-device Time Profiler samples at a lower rate, so a missing short call does not prove it never ran. Compare detached runs only with detached runs.

## Interpret

- System power is a share of total battery energy per hour (`%/hr`). It is not app power.
- CPU, GPU, display and network impact are relative scores. Compare them on the same device; they differ between models. Do not convert them to watts or add them up.
- Values in WWDC demos and blog posts (CPU impact 1 versus 21, 10.5%/hr) are examples, not budgets.
- For a CPU lane, use Call Tree and Heaviest Stack Trace over the same interval. For network, use Network Connections and HTTP Traffic.
- Energy Gauges, MetricKit, Organizer and XCTest metrics add context, but they do not measure this interval's energy. XCTest has no general power metric.
