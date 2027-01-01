# Android 17 changes that affect BLE apps

Sources: [all-app changes](https://developer.android.com/about/versions/17/behavior-changes-all), [target-37 changes](https://developer.android.com/about/versions/17/behavior-changes-17), [background audio](https://developer.android.com/about/versions/17/changes/bg-audio), [`BluetoothDevice`](https://developer.android.com/reference/android/bluetooth/BluetoothDevice).

| Change | Applies to | What to do |
|---|---|---|
| Autonomous re-pairing after bond loss | every app on Android 17 | see below |
| `setPin(byte[])` deprecated | needs `BLUETOOTH_PRIVILEGED` at target 37 | leave pairing to the system UI |
| `connectGatt(Context, ...)` deprecated | API 37 | use settings, executor and callback; keep a branch for older SDKs |
| RFCOMM stream returns `-1` on close or drop | target 37, Classic sockets only | handled in `android-bluetooth-sockets`; GATT callbacks are unaffected |
| Background activity launch hardening | target 37 | show a notification the user taps instead of opening an activity from a BLE callback |
| Background audio hardening | every app; stricter at target 37 | see below |
| Cross-profile loopback blocked | every app | matters only to BLE gateways that bridge profiles over localhost; same-profile loopback still works, and the guidance names no permission that restores it |

## Re-pairing

- The system repairs a lost bond itself and asks the user to confirm. `ACTION_PAIRING_REQUEST` carries `EXTRA_PAIRING_CONTEXT`; the repair value is `PAIRING_CONTEXT_REPAIRING`. Some articles name `PAIRING_CONTEXT_AUTONOMOUS`, which does not exist.
- Do not intercept or auto-confirm this flow.
- Old keys are replaced only if re-pairing succeeds at equal or higher security.
- On Android 17, `ACTION_KEY_MISSING` (public since API 36) is broadcast only when the repair fails. Handle it as a user-visible "pair again" state. It can also signal an impersonating device.
- Test by deleting the bond on the peripheral and reconnecting.

## BLE-triggered audio

Playback and volume calls fail silently in the background; an audio focus request returns `AUDIOFOCUS_REQUEST_FAILED`. Every app needs a visible activity or a foreground service other than `SHORT_SERVICE`. At target 37 a background app's service must also have while-in-use capability, which a service started from the background usually lacks. Apps with the exact-alarm permission using `USAGE_ALARM` are exempt. Adding `connectedDevice|mediaPlayback` to the type does not grant the capability.

```bash
adb shell cmd audio set-enable-hardening throw   # fail loudly; "enable" keeps failures silent
adb shell dumpsys audio | grep AudioHardening
adb shell cmd audio set-enable-hardening disable # turns off all restrictions
```

`level: partial` means no foreground service was running. `level: full` means the service lacked while-in-use capability. Both `enable` and `throw` apply the target-37 rule to every app and ignore the alarm exemption.

## Not Android 17 changes

Scan-restart throttling, private address rotation, and `connectedDevice` enforcement (Android 14) are all older.
