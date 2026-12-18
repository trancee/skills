# GATT connection and operation lifecycle

Sources: [BluetoothDevice](https://developer.android.com/reference/android/bluetooth/BluetoothDevice), [BluetoothGattConnectionSettings](https://developer.android.com/reference/android/bluetooth/BluetoothGattConnectionSettings), [BluetoothGatt](https://developer.android.com/reference/android/bluetooth/BluetoothGatt), and [BluetoothGattCallback](https://developer.android.com/reference/android/bluetooth/BluetoothGattCallback).

API 37 connection:
```kotlin
val settings = BluetoothGattConnectionSettings.Builder()
    .setTransport(BluetoothDevice.TRANSPORT_LE)
    .setAutoConnectEnabled(autoConnect)
    .setAutomaticMtuEnabled(true)
    .build()
val gatt = device.connectGatt(settings, executor, callback)
```

Opportunistic mode is not auto-connect. Use the [37.2 Bluetooth API diff](https://developer.android.com/sdk/api_diff/37.2/changes/pkg_android.bluetooth) before adding RSSI/pathloss thresholds. Compile against 37.2 and guard the optional setters with `Build.VERSION.SDK_INT_FULL >= Build.VERSION_CODES_FULL.CINNAMON_BUN_2`; plain `SDK_INT >= 37` also matches 37.0/37.1. Thresholds influence the next LE connection attempt, are not a disconnect policy, and can be relaxed by other apps' requests.

Model one owner:
`Idle -> Scanning/Connecting -> Connected -> Discovering -> Configuring -> Ready -> Disconnecting -> Closed/RetryWait`.
Every attempt gets an epoch and GATT instance. A callback advances state only when both match. Evaluate status before newState. On terminal failure cancel timeout/current/queued operations, disconnect when meaningful, close exactly once, then route cause/evidence/retry diagnosis to `android-ble-gatt-status`.

Delegate asynchronous request serialization, callback matching, cancellation, timeout reset, and subscription composites to `android-ble-gatt-queue`. This lifecycle owns GATT instance/epoch/readiness and must reset that queue before retiring the epoch.

API 33+ methods accept immutable value bytes and read/notification callbacks provide value bytes. Prefer them over mutable `.value` state. `onServiceChanged` invalidates discovered objects and resets queued operations.

Android 14+ first-client MTU behavior and API 37 automatic MTU (on by default) require one MTU owner. Disabling automatic MTU does not prevent exchange by another client/profile or an explicit `requestMtu`. Observe `onMtuChanged`; size payloads from the effective MTU, procedure overhead and peer limits.
