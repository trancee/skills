# Device targeting and shell execution

Target selectors:
- `-s SERIAL`: exact device/emulator/network endpoint; overrides `ANDROID_SERIAL`
- `-t TRANSPORT_ID`: exact current transport from `devices -l`
- `-d`: sole USB device only
- `-e`: sole TCP/IP/emulator transport only

Automation always selects explicitly and revalidates after reconnect/reboot. Hash serials in logs. `wait-for-device` waits for transport, not Android boot; follow with `adb -s SERIAL shell getprop sys.boot_completed` and any required package/user/unlock readiness.

Use a process argument vector on the host. AOSP [`adb shell`](https://android.googlesource.com/platform/packages/modules/adb/+/refs/heads/main/client/commandline.cpp) joins trailing arguments into one unescaped remote shell string. For literal arguments in automation, pass one quoted remote command, for example Python `subprocess.run([adb, "-s", serial, "shell", "-T", shlex.join(remote_argv)], check=True, timeout=timeout)` with a validated `remote_argv`. For an interactive host shell, preserve the remote quotes through host parsing as the official example does:
```bash
adb -s SERIAL shell setprop key "'two words'"
```

Use `shell -T` for noninteractive text scripting and default remote exit-code separation. `shell -x` disables remote exit codes and stdout/stderr separation, so avoid it in verification scripts. Use PTY only for interactive commands.

Use `exec-out` for raw binary stdout:
```bash
adb -s SERIAL exec-out screencap -p
```

Validate command names and option values as well as quoting literal arguments. When a remote pipeline is required, keep the shell syntax fixed, quote each data argument, and test the command actually received by the remote shell.
