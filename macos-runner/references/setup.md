# Install and register a Mac

1. **Check the architecture in a native shell.** On Apple silicon, a translated shell reports `x86_64`. If `sysctl -in sysctl.proc_translated` prints `1`, switch to a native shell. `arm64` needs the `osx-arm64` package and Intel needs `osx-x64`.
2. **Prepare Xcode.** Check `xcodebuild -version` and `xcrun --sdk iphoneos --show-sdk-path`. Command Line Tools alone are not enough. With several Xcode versions, set `DEVELOPER_DIR` in the workflow instead of changing the global selection from CI.
3. **Download the offered version.** Open **Settings → Actions → Runners → New self-hosted runner** at the intended scope. GitHub rolls versions out gradually, so the offered version can be older than the latest release. Compare `shasum -a 256` with the published digest for that version and architecture.
4. **Use a fresh directory** in the runner account's home. Do not share a runner root or work directory between registrations. Protected folders such as Documents can trigger privacy prompts.
5. **Register** without the token on the command line, so that the operator can type it at the prompt:

   ```bash
   ./config.sh --url https://github.com/EXAMPLE-ORG \
     --runnergroup trusted-macos --name mac-ci-01 --labels trusted-macos-arm64
   ```

   Omit `--runnergroup` at repository scope. The labels `self-hosted`, `macOS` and the architecture are added automatically.
6. **Test in the foreground.** `./run.sh` must print `Listening for Jobs`. Stop it before starting the service; never run both for one registration.
7. **Install the service without `sudo`**, in the runner account's logged-in session:

   ```bash
   ./svc.sh install && ./svc.sh start && ./svc.sh status
   ```

   This creates a user LaunchAgent in `~/Library/LaunchAgents`. The `.service` file holds the path of its plist.

**The LaunchAgent starts only after that user logs in.** A successful `svc.sh start` does not show that the runner recovers from a reboot. Reboot in an approved window and check that it returns to Idle. If it must work before login, design and test a separate startup configuration that runs `runsvc.sh` as the unprivileged account ([service docs](https://docs.github.com/en/actions/how-tos/manage-runners/self-hosted-runners/configure-the-application)).

Older walkthroughs use hosted-image variables such as `ImageOS` and `XCODE_12_DEVELOPER_DIR`, or an admin runner account. Do not copy either.

Service facts come from the [2.338.2 template](https://github.com/actions/runner/blob/v2.338.2/src/Misc/layoutbin/darwin.svc.sh.template). Read the installed script when you diagnose another version.
