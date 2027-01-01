# GATT connection lifecycle

Sources: [`BluetoothGattConnectionSettings`](https://developer.android.com/reference/android/bluetooth/BluetoothGattConnectionSettings), [`BluetoothGatt`](https://developer.android.com/reference/android/bluetooth/BluetoothGatt), [`BluetoothGattCallback`](https://developer.android.com/reference/android/bluetooth/BluetoothGattCallback).

```kotlin
val settings = BluetoothGattConnectionSettings.Builder() // API 37
    .setTransport(BluetoothDevice.TRANSPORT_LE)
    .setAutoConnectEnabled(autoConnect)
    .setAutomaticMtuEnabled(true)
    .build()
val gatt = device.connectGatt(settings, serialExecutor, callback)
```

On older APIs use a `connectGatt` overload with explicit `TRANSPORT_LE`.

## Settings

- **Auto-connect** waits for the peer and reconnects after a peer disconnect or range loss. Direct connect fails if the peer is absent and never reconnects.
- **Opportunistic** does not hold the link: it drops when no other client remains.
- **Automatic MTU** defaults to on. Turning it off does not stop another client or an explicit `requestMtu` from triggering the exchange.
- **RSSI/pathloss thresholds** need API 37.2. They influence when an LE auto-connection starts, depend on the controller, can be relaxed by another app's request, and never disconnect an existing link.

Guard 37.2 calls, because `SDK_INT >= 37` also matches 37.0 and 37.1:

```kotlin
if (Build.VERSION.SDK_INT_FULL >= Build.VERSION_CODES_FULL.CINNAMON_BUN_2) { /* thresholds */ }
```

Android 9 and lower process one connection request at a time and queue the rest.

## One owner per connection

1. Give each attempt an ID and store it before calling `connectGatt`. A callback may change state only if both its `gatt` and the attempt ID match.
2. Discover services after `GATT_SUCCESS` with `STATE_CONNECTED`. Report ready only after discovery, MTU and CCCD writes finish.
3. On a terminal event, fail queued operations, then close that GATT exactly once. Close rules and retries are in `android-ble-gatt-status`.

Have one owner for MTU. Take payload size from `onMtuChanged`, not from the requested value: on Android 14+ the first request becomes 517 and later ones are ignored.
