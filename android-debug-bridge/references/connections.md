# Wi-Fi, mDNS and USB by version

Source: [Platform-Tools release notes](https://developer.android.com/tools/releases/platform-tools) and the [ADB guide](https://developer.android.com/tools/adb). Where they disagree about openscreen, follow the release notes.

## Pair and connect

Secure pairing needs Android 11+ on phones or Android 13+ on TV and Wear. The pairing port and the connection port differ: use the one in the pairing dialog for `adb pair`, and the one on the main Wireless debugging screen for `adb connect`.

```bash
adb pair IP:PAIR_PORT        # enter the code at the prompt, not on the command line
adb connect IP:CONNECT_PORT  # only if mDNS does not connect automatically
```

- From 37.0.3, `adb pair --qr` prints a QR code to scan from the device's Wireless debugging screen. Treat the code as a temporary credential; keep it out of logs and screenshots.
- From 34.0.5, a failed `adb pair` exits 1. Earlier versions exit 0, so scripts must read the output.
- Automatic reconnection on trusted networks (ADB Wi-Fi 2.0) needs Android 17+ and adb 37+.

## Does this network carry mDNS?

`adb mdns check` shows only that discovery is running on the host. To test the network, turn on Wireless debugging on the device, then stream discovered services:

```bash
adb mdns track-services --proto-text   # streams until interrupted; use a timeout in scripts
```

- A `tls` service with the device's IP and port: mDNS works.
- Empty output: the network does not pass mDNS, for example because of client isolation, a VPN or a firewall. Use `adb connect IP:PORT` or USB.
- Only a `tcp` entry (`_adb._tcp`): a legacy TCP device, not evidence that Wireless debugging is discoverable.
- `mdns_service_version: "2.0"` or higher: the device supports ADB Wi-Fi 2.0.

`track-services` works in 37.0.3 although `adb help` lists only `check` and `services`.

If discovery itself is off, read `adb server-status`. Expect `mdns_enabled: true` and `mdns_backend: LIBADBMDNS`.

| Variable (read when the server starts) | Effect |
| --- | --- |
| `ADB_MDNS` | `0` disables mDNS; otherwise it is on. If `mdns_enabled` is false, set it to `1` and restart the server. |
| `ADB_MDNS_AUTO_CONNECT` | Services allowed to connect automatically; default `adb-tls-connect`. |
| `ADB_MDNS_OPENSCREEN` | **No effect from 37.0.1**, which removed the openscreen backend. In 37.0.0 it selected openscreen as a fallback. The ADB guide and man page still recommend it. |

## USB backend

| Version | Linux | macOS | Windows |
| --- | --- | --- | --- |
| 37.0.1 | udev netlink hotplug | legacy by default; `ADB_LIBUSB=1` opts into libusb | libadbusb; `ADB_USB_LEGACY=1` reverts |
| 37.0.3 | libadbusb; `ADB_USB_LEGACY=1` reverts | libadbusb; `ADB_USB_LEGACY=1` reverts | as 37.0.1 |

On Linux, 37.0.3 polls USB every 1000 ms; change it with `ADB_USB_LINUX_POLL_INTERVAL_MS`. Undo a diagnostic override afterward, because every client shares the server.

## Other 37.x changes

- 37.0.1: `ADB_TRACE` accepts levels, such as `usb:v, services:w`. The server log, whose path is in `adb server-status`, names the process chain that asked for `kill-server`.
- 37.0.3: `adb install --fastdeploy` is deprecated in favor of `android install`. `--deprecated-fastdeploy` is a temporary escape.
- 37.0.2 never left Canary.
- 37.0.4 Canary only:
  - reconnects Wi-Fi devices after a TCP drop, and fixes large USB transfers on Linux
  - fixes macOS mDNS restarts that drop discovered devices
  - adds `adb mdns enable-code`, which enables pairing codes on a connected device from a trusted host
  - on macOS 27.2+, gives adb its own Local Network permission. This fixes `EHOSTUNREACH` after the app that started the server closes; `ADB_MACOS_DISCLAIM=0` turns it off.
