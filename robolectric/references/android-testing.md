# Android testing

## Lifecycle

- Prefer `ActivityScenario` (`androidx.test:core`; `androidx.test.ext:junit` for `AndroidJUnit4`). Use `Robolectric.buildActivity` when you need single callbacks. Close either one with `use` or try-with-resources.
- `ActivityController.setup()` reaches the resumed state. `pause().stop()` does not destroy the activity.
- A recorded started `Intent` does not prove that the destination Activity ran. Assert its component and extras, and launch the destination in its own test.

Sources: [AndroidX](https://robolectric.org/androidx_test/), [first test](https://robolectric.org/writing-a-test/).

## Loopers and clocks

PAUSED is the default. Posts to the main loop wait until you run them, but setup and AndroidX or Espresso helpers can idle the loop themselves. Background loopers run on their own threads.

```java
handler.postDelayed(callback, 1000);
shadowOf(Looper.getMainLooper()).idleFor(Duration.ofMillis(999));
// The effect must not be visible yet.
shadowOf(Looper.getMainLooper()).idleFor(Duration.ofMillis(1));
// The effect must be visible now.
```

- `idle()` runs work that is due now. `runToEndOfTasks()` can hide ordering bugs, and hangs on recurring work.
- Moving a looper forward does not move `delay()` in a coroutine test or finish an executor. Advance the coroutine scheduler first, then idle the looper for the Android work it posted.
- `LEGACY` LooperMode is deprecated and does not work above API 36. It is unrelated to `LEGACY` graphics.
- Wrong scheduled-task times or stale Choreographer callbacks on 4.18: try 4.18.1 before changing app timing.

Source: [LooperMode](https://github.com/robolectric/robolectric/blob/0706415db828e1bdcf4f0c820784fa760d0185a2/annotations/src/main/java/org/robolectric/annotation/LooperMode.java).

## Resources and qualifiers

- `@Config(qualifiers = "fr-rFR-w360dp-h640dp-xhdpi")` uses Android's qualifier order without the `values-` prefix. `+land` adds to earlier qualifiers; `land` replaces them.
- `RuntimeEnvironment.setQualifiers("+land")` updates resources but does not notify existing activities. Call `controller.configurationChange()` afterwards, then get the Activity again.
- `ResourcesMode.NATIVE` is separate from `GraphicsMode.NATIVE`.

Sources: [device configuration](https://robolectric.org/device-configuration/), [build integration](https://robolectric.org/build-system-integration/).

## Espresso and Compose

- Espresso matching and actions work. UIAutomator and system apps need a device.
- For Compose, add `androidx.compose.ui:ui-test-junit4` to `testImplementation`, and `ui-test-manifest` to `debugImplementation` for the default host. `createAndroidComposeRule<OwnActivity>()` needs that Activity in the tested manifest.
- A semantics assertion does not check pixels. Compose Multiplatform's non-Android tests do not run on Robolectric.

Source: [Compose build used by Robolectric](https://github.com/robolectric/robolectric/blob/0706415db828e1bdcf4f0c820784fa760d0185a2/integration_tests/composeui/build.gradle.kts).

## Custom shadows

- Try the built-in shadow's API first. Prefer an injected dependency for code the app owns.
- Shadow the class that **declares** the method, with the same signature and staticness. The shadow needs a public no-arg constructor.
- Keep the inheritance chain when you replace an existing framework shadow.
- Get it with `Shadow.extract(realObject)`. There is no generated `shadowOf` overload for it.
- Calls on the `@RealObject` are still intercepted, so calling the same method recurses. Use `Shadow.directlyOn` for the real implementation.
- Reset static shadow state in teardown unless a registered `ShadowProvider` resets it.
- Assert how the app reacts, not that the shadow returned its configured value.

Sources: [extending](https://robolectric.org/extending/), [architecture](https://robolectric.org/architecture/).

## Native graphics

Use `@GraphicsMode(GraphicsMode.Mode.NATIVE)` for real Canvas, Bitmap or text output. Since 4.18 it runs on Linux x86_64 and aarch64, macOS x86_64 and aarch64, and Windows x86_64. `LEGACY` SQLite does not work on Linux arm64 or Apple silicon. The loader needs temporary storage where it can extract and execute libraries. Host pixels do not prove device GPU or font output.

Source: [GraphicsMode](https://github.com/robolectric/robolectric/blob/0706415db828e1bdcf4f0c820784fa760d0185a2/annotations/src/main/java/org/robolectric/annotation/GraphicsMode.java).
