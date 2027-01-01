# Background work and process death

Sources: [background BLE guide](https://developer.android.com/develop/connectivity/bluetooth/ble/background), [companion pairing](https://developer.android.com/develop/connectivity/bluetooth/companion-device-pairing).

Scanning with a callback and holding a connection both work in the background, but only while the process lives.

- **`PendingIntent` scan** starts a dead process on a match. Follow it with a Worker or job for short exchanges. From Android 12 it cannot start a foreground service directly. Periodic wake-ups just to scan are discouraged.
- **Companion Device Manager** associates a device through system UI, without location permission. Use `startObservingDevicePresence()` to be woken. `REQUEST_COMPANION_RUN_IN_BACKGROUND` or `REQUEST_COMPANION_START_FOREGROUND_SERVICES_FROM_BACKGROUND` allows the background start.
- If the accessory rotates resolvable private addresses, call `createBond()` as well, or presence observation cannot recognize it. Non-bonded rotating addresses are not supported.
- An association is not a bond, and neither is an active connection.
- **`connectedDevice` service** keeps process priority for a visible session. It does not protect the link from process death. Stop it when the work ends; see [permissions-manifest.md](permissions-manifest.md).

Persist the association or application ID, transfer checkpoint, desired subscriptions and user intent. Never persist `BluetoothGatt`, characteristics or handles. After a restart, recheck permission, adapter and association before reconnecting, and decide what notifications missed in between mean for the product. Treat a user stop as final until the user starts again.
