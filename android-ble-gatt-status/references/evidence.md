# Evidence for a GATT failure

Work down the layers until one explains the failure.

1. **App timeline.** Monotonic time, attempt ID, GATT identity hash, event, status in decimal and hex, state, elapsed time, retry decision. Add permission, adapter, bond and process state, and the age, RSSI and connectable flag of the scan result. Use a per-session pseudonym instead of the address or name.
2. **Android.** Bluetooth logcat tags, `adb shell dumpsys bluetooth_manager`, a bugreport, the exact build fingerprint, and `ApplicationExitInfo` if the process died.
3. **Controller.** Enable the HCI snoop log in developer options, then restart Bluetooth. Match by time: create connection, command status, connection complete, encryption, disconnect reason. A missing create-connection command means the request never reached the radio.
4. **Air or peer.** A sniffer, or the peripheral's own log: was it advertising as connectable, at its connection limit, restarting, or missing the bond?

## What each claim needs

| Claim | Evidence |
|---|---|
| App bug | A state violation precedes the failure, and fixing it removes the failure over repeated runs |
| Peer or radio | HCI or peer log shows the rejection, timeout or disconnect, and controls agree |
| Android or OEM | A minimal app reproduces it on that build but not on controls, with a bugreport and HCI log |
| Unknown | Only an opaque status, or controls that disagree |

Capture state before and after a Bluetooth toggle, reboot or reinstall. Recovery alone does not show the cause.
