# ADB architecture and version ownership

ADB has a host client, one host server (normally localhost TCP 5037), and a device daemon (`adbd`). All host clients share the server, so `kill-server`, server environment, keys, backends, and version affect concurrent Android Studio/scripts/devices.

Install Platform-Tools with Android Studio SDK Manager or `sdkmanager "platform-tools"`; standalone archives must come from Google. Prefer latest stable Platform-Tools because they are intended to be backward compatible with older Android releases.

Resolve one executable:
- Linux/macOS: `command -v adb`, `adb version`, SDK root/platform-tools path
- Windows: `where adb`, `adb version`
- compare Android Studio’s configured SDK with terminal PATH

`adb version` reports protocol version, package version/build, executable path, and host OS. `adb server-status` (recent versions) reports executable/log/key paths, USB/mDNS backend, trace, and burst mode. A distro build suffix may differ from Google packaging; record it.

ADB 37 changes:
- adb 37.0.0 and Android 17 introduce Wi-Fi 2.0 automatic trusted-network reconnection
- 37.0.1 removes the openscreen mDNS backend; `ADB_MDNS_OPENSCREEN` no longer has effect and `LIBADBMDNS` is the only backend
- `ADB_TRACE` accepts per-category log levels in 37.0.1, for example `usb:v, services:w`
- 37.0.1 Linux uses udev netlink for hotplug; 37.0.1 Windows defaults to libadbusb, and 37.0.1 macOS defaults to legacy USB (`ADB_LIBUSB=1` opts into libusb there)
- 37.0.3 stable introduces libadbusb on Linux/macOS. On Linux it polls the USB bus (default 1000 ms, see `ADB_USB_LINUX_POLL_INTERVAL_MS`) rather than relying on netlink hotplug. `ADB_USB_LEGACY=1` selects the legacy backend; scope diagnostic overrides to the affected server and restore them afterward
- 37.0.3 stable supports terminal QR pairing and deprecates `adb install --fastdeploy`; use ordinary `adb install` or evaluate `android install` instead of depending on `--deprecated-fastdeploy`
- [Platform-Tools release notes](https://developer.android.com/tools/releases/platform-tools) list 37.0.4 wireless reconnection and Linux transfer fixes as Canary; do not assume them on stable or offer them as an unrequested upgrade

The main ADB guide still contains older openscreen recovery text. Prefer the current Platform-Tools release note for the installed version.
