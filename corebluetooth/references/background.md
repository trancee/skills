# Background, restoration and Channel Sounding

## Background modes

Add `bluetooth-central` or `bluetooth-peripheral` to `UIBackgroundModes` only for a feature the user can see. A wake gives a short time to handle the event, not continuous execution.

| In the background | Behavior |
|---|---|
| Scan | needs explicit service UUIDs; the allow-duplicates option has no effect; discovery is slower and merged |
| Advertise | the local name is dropped; service UUIDs move to an overflow area that only iOS devices scanning for exactly those UUIDs can see; slower |
| Connected peripheral | delegate events wake the app in central mode |
| Local peripheral | reads, writes and subscriptions wake the app in peripheral mode |

**iOS 26+ with a Live Activity:** if the app has created a `CBManager` and starts a Live Activity *before* going to the background, it keeps foreground Bluetooth privileges, including scans without service UUIDs and with duplicates ([overview](https://developer.apple.com/documentation/corebluetooth)). The activity must be a real feature, not a way to stay alive.

## State restoration

Restoration lets the system relaunch a terminated app for pending connections, scans or advertising.

1. Give each manager its own fixed identifier. Pass it every time you create the manager, early in launch.
2. Implement `willRestoreState`. Keep strong references to the restored peripherals and set their delegates again.
3. Look at what is already scanning, connected, discovered or subscribed, and do only what is missing. Starting over duplicates work.

Scene-based apps get `nil` launch options, so the identifiers cannot be read from there; store them yourself. Do not promise a relaunch after the user force-quits the app.

## Channel Sounding

iOS 27 adds distance measurement ([sample](https://developer.apple.com/documentation/corebluetooth/measuring-distance-between-devices-using-channel-sounding)). It needs an iPhone 17 or later, a Bluetooth 6.3 peripheral with Channel Sounding, and pairing through AccessorySetupKit. The Simulator does not support it.

Create `CBCentralManager` only **after** pairing finishes. Creating it earlier shows the Bluetooth permission prompt and blocks the accessory picker. Check `supports(.channelSounding)` after `.poweredOn`.
