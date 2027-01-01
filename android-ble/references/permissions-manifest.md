# Permissions and foreground services

Sources: [Bluetooth permissions](https://developer.android.com/develop/connectivity/bluetooth/bt-permissions), [connected-device services](https://developer.android.com/develop/background-work/services/fgs/service-types#connected-device).

## Target 31+

| Runtime permission | Needed for |
|---|---|
| `BLUETOOTH_SCAN` | scanning, Classic discovery, `cancelDiscovery()` |
| `BLUETOOTH_CONNECT` | connecting, bonding, GATT client and server, sockets |
| `BLUETOOTH_ADVERTISE` | advertising, making the device discoverable |

- Cap `BLUETOOTH` and `BLUETOOTH_ADMIN` with `maxSdkVersion="30"`. Older versions also need their location permission to scan.
- `neverForLocation` asserts that scan results never yield location, and it filters some beacons out of results. Without it, request location as well.
- Mark `android.hardware.bluetooth_le` required only if the app is useless without BLE. Check the adapter, scanner and advertiser at run time.
- Recheck permissions at each external trigger and after process restart. On revocation, stop scans, close GATT, and show a state the user can act on. Do not swallow `SecurityException`.
- Apps targeting 33+ cannot turn Bluetooth on or off; use `ACTION_REQUEST_ENABLE`.

## Foreground service, target 34+

Declare `FOREGROUND_SERVICE`, `FOREGROUND_SERVICE_CONNECTED_DEVICE` and `android:foregroundServiceType="connectedDevice"`. One prerequisite must also hold before the service starts: a granted `BLUETOOTH_CONNECT`, `BLUETOOTH_SCAN` or `BLUETOOTH_ADVERTISE`, or a declared permission from the linked list, such as `CHANGE_NETWORK_STATE`. Otherwise starting it throws `SecurityException`.

The type does not authorize a background start, and it does not permit background audio; see [android17.md](android17.md).
