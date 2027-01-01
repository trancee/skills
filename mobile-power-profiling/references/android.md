# Android Studio Power Profiler

Sources: [Power Profiler](https://developer.android.com/studio/profile/power-profiler), [profiling overview](https://developer.android.com/studio/profile), [2024 A/B article](https://android-developers.googleblog.com/2024/04/how-to-effectively-ab-test-power-consumption-for-your-android-app-features.html).

## Eligibility

- ODPM (on-device power rails) is documented for Pixel 6 and later. The docs also mention Android 10/API 29+, but that does not promise rails on every such device. Available rails (CPU big/mid/little, GPU, memory, display, WLAN, cellular, camera, GPS and others) differ by device.
- Measure a release-like **profileable** build: `<profileable android:shell="true" />` inside `<application>`, checked in the merged manifest. A debuggable build adds overhead. Never compare a debuggable build with a profileable one.
- The general profiler docs recommend AGP 7.3+ and an API 29+ device with Google Play.

## Record

1. Select the physical device and the release variant, then use **More actions > Profile 'app' with low overhead**.
2. In the Profiler Home tab, select the process and the task that records a System Trace. Use **Start profiler task from** to choose process start or attach. Include startup only if startup is the question.
3. Run the scripted workload and stop. Read Power Rails, Battery and CPU activity for the same interval and the same rail set in both variants.
4. Past Recordings lasts only for the current Studio session, so use Export recording to keep evidence.

The 2024 article's path (Run Configuration > Profiling > Start this recording on startup) describes older Studio.

Mark the workload with `android.os.Trace` sections. Begin and end a synchronous section on the same thread. Work that crosses threads needs the async API with a matching name and cookie.

## Interpret

- Rails are **device-wide**. Studio labels such as "app battery usage" do not change that. Other apps and the OS add noise.
- Name the rails you summed. Do not add a total and its own subsystem rails.
- `mW` is a rate; `J` and `mWh` are amounts. A plain average of samples is wrong when sample spacing varies.
- Devices without ODPM may still report capacity (%), charge (µAh) or current (µA). Charge is not energy, and current becomes power only with voltage, sign and charging state known.
- The article's video test measured about 1,352 mW versus 741 mW, roughly 45% lower in the selected WLAN, CPU and memory rails. It does not show 45% better battery life.
- A wakelock near a power rise is a lead. Power data alone does not identify its holder.
