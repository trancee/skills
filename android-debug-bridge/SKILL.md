---
name: android-debug-bridge
description: "Use for Android adb setup, USB/emulator/Wi-Fi targets, pairing, shell, APKs, files, ports, logcat, and transport diagnosis. Not for fastboot, fleet management, or non-Android shells."
compatibility: "Uses Android SDK Platform-Tools 37.0.3 stable documentation. Platform-Tools are intended to remain backward compatible. Wireless pairing requires Android 11+ phones or Android 13+ TV/Wear; ADB Wi-Fi 2.0 requires Android 17+ and adb 37+. Inspector requires Python 3.11+."
metadata:
  category: "android-compose"
  author: "Philipp Grosswiler"
  tags: "android-device-tools"
  source: "https://developer.android.com/tools/adb"
  sourceVersion: "Platform-Tools 37.0.3 stable (November 2026); 37.0.4 Canary; AOSP adb shell/reconnect command handling"
  createdBy: "github-copilot/gpt-5.6-sol"
  createdAt: "2026-08-31T10:08:58+02:00"
  updatedBy: "github-copilot/claude-opus-5.6"
  updatedAt: "2027-01-01T15:57:55+01:00"
---

# Android Debug Bridge

## Purpose

Drive adb safely from scripts and diagnose USB, Wi-Fi, pairing and mDNS transports, including behavior that changed across Platform-Tools 37.

## Prerequisites

Platform-Tools 37.0.3 is the stable baseline; 37.0.4 is Canary, so do not offer its fixes as stable. Recent adb works with old Android releases. For the version that changed a behavior, or any Wi-Fi, mDNS or QR-pairing question, read [connections](references/connections.md).

## Limitations

adb cannot bypass device authorization. Fastboot flashing, device-fleet policy and app code are out of scope; for traces use `perfetto`, since Platform-Tools no longer ships systrace.

## Target one device

Pass `-s SERIAL` or `-t TRANSPORT_ID` on every automated command. `-s` overrides `ANDROID_SERIAL`. A transport ID changes on reconnect, and a Wi-Fi serial changes with the address, so list devices again after a reboot or server restart.

`device` state and `wait-for-device` prove only that adbd is connected. Check boot separately, for example on an authorized emulator:

```bash
adb -s emulator-5554 shell -T getprop sys.boot_completed
```

`1` means boot completed. It does not mean the user is unlocked or that a given service or app is ready.

## Traps

- **Remote quoting.** `adb shell` joins its arguments with spaces and does not escape them, so a host argument vector does not preserve remote argument boundaries ([source](https://android.googlesource.com/platform/packages/modules/adb/+/refs/heads/main/client/commandline.cpp)). Send one quoted string:
  ```python
  subprocess.run([adb, "-s", serial, "shell", "-T", shlex.join(remote_argv)],
                 check=True, timeout=timeout)
  ```
  From an interactive host shell, quote twice: `adb shell setprop key "'two words'"`.
- **Exit codes.** `shell -x` disables remote exit codes and stdout/stderr separation. Use `shell -T` in scripts.
- **Binary output.** Use `exec-out`, for example `adb -s SERIAL exec-out screencap -p > screen.png`.
- **Server-wide commands.** `adb kill-server` interrupts every client on the host, including Android Studio. `adb reconnect offline` resets all offline and unauthorized transports even with `-s` or `-t`. To recover one Wi-Fi device, use `adb disconnect HOST:PORT`, then `adb connect HOST:PORT`.
- **Port mappings.** `forward` and `reverse` silently replace an existing mapping unless given `--no-rebind`. `tcp:0` allocates a free port and prints it. Remove your own mapping, not `--remove-all`.
- **Two adb copies.** Clients share one server on TCP 5037. Compare `adb version` (it prints the executable path) with the SDK that Android Studio uses before blaming a device.

## Safety

Get explicit approval for the exact effect and target before these commands:

- `adb shell cmd testharness enable` **factory-resets** the device. It is not a cleanup command.
- `pm clear` and `uninstall` delete app data; `uninstall -k` keeps it. Name `--user` when profiles exist.
- `root`, `remount`, `disable-verity`, `sideload`, recovery or bootloader reboots, and global settings change the whole device.
- `adb tcpip PORT` opens the legacy TCP transport. Use it only on an isolated network for Android 10 or lower, then run `adb usb`. Never expose the host server with `adb -a` without a secured design.

On `unauthorized`, unlock the device and accept the RSA prompt first; do not start by deleting keys. Record a start time rather than clearing shared logcat buffers. Bug reports contain accounts, identifiers and app state, so restrict access and redact before sharing.

## Available Scripts

Finn code mode: if `run_script` lists `bash`, set `code` to `bash(command=...)` with the shell example and its required working directory. Otherwise use the CLI directly. Stop on denial.

Run from the skill package. ADB probes may start the host server; they do not mutate a device.

| Script | When to run | Command |
| --- | --- | --- |
| `scripts/inspect-adb.py` | Inspect the local SDK executable, host server, and attached transports with a per-command timeout. | `python3 scripts/inspect-adb.py --timeout 5` |

Use `--adb path/to/adb` for a pinned SDK and `--mdns` for wireless discovery. Text output hashes device serials by default; don't use `--show-serials` unless explicitly requested. `--json` includes raw command output even when structured serials are hashed; keep it private and redact device identifiers, paths, and endpoints before sharing.
