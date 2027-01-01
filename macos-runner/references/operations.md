# Diagnose and maintain a runner

## Symptoms

**Job queued while the runner is Idle.** Compare `runs-on` with the exact group and labels, then check repository visibility and workflow restrictions on the group. Do not widen access to test routing. GitHub requeues an assigned job that is not picked up within 60 seconds, and fails a job queued for more than 24 hours.

**Runner offline.** As the runner account, run `./svc.sh status`. Read the plist path from `.service` rather than guessing the launchd label, then follow the log paths in that plist and the newest `_diag/Runner_*.log`. Stop the service before trying `./run.sh`. For network faults, use the [connectivity check](https://docs.github.com/en/actions/how-tos/manage-runners/self-hosted-runners/monitor-and-troubleshoot#checking-self-hosted-runner-network-connectivity). Do not disable TLS validation.

**Works in a shell, fails in a job.** The service uses the `PATH` saved in `.path`, not your shell profile. Prefer an explicit tool path or `DEVELOPER_DIR` in the job. To change the service `PATH`:

1. Drain and stop the service.
2. Run `./env.sh` from the runner root with the intended `PATH`.
3. Start the service and run the smoke job.

`env.sh` rewrites `.path`, but only **adds** missing entries to `.env`. It does not refresh values already there.

**JavaScript action breaks after a runner update.** From [2.339.0](https://github.com/actions/runner/pull/4836), the runner bundles only Node 24. Actions that declare `node12`, `node16` or `node20` still load, but run on Node 24, and the old opt-out is gone. Update the action. Changing `PATH` or the job's `node` has no effect. Check the installed runner version, because rollout is gradual.

## Updates

Leave automatic updates on; `_diag/SelfUpdate*` records them. If you turn them off, you normally have 30 days to install each release, and a critical security update can block jobs sooner ([policy](https://docs.github.com/en/actions/reference/runners/self-hosted-runners#runner-software-updates-on-self-hosted-runners)). macOS and Xcode are not updated by the runner. Run the smoke job after changing either.

## Retire a runner

1. Stop routing jobs to it and wait for the current job.
2. Run `./svc.sh uninstall` as the runner account. [Registration removal is refused while the service is configured](https://github.com/actions/runner/blob/v2.338.2/src/Runner.Listener/Configuration/ConfigurationManager.cs). If uninstall fails because the LaunchAgent is already unloaded, check `./svc.sh status` and have the administrator remove that exact job.
3. Run `./config.sh remove` and let the operator type the removal token.
4. Check that the GitHub entry and the local service are gone.

Forcing removal in GitHub leaves all files on the Mac. Deleting the work directory does not restore trust after arbitrary code has run; rebuild the Mac before moving it to another trust level. After a suspected compromise, isolate it and rotate every credential the account could reach.
