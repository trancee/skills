# SSH keychain and certificate trust

## Separate the gates

| Gate | Evidence | Repair |
|---|---|---|
| Identity | `security find-identity -v -p codesigning KEYCHAIN` | Certificate **and matching private key**; valid code-signing EKU/expiry |
| Chain | No chain warning; issuer/intermediate available under System Default trust | Correct Apple intermediate from Apple PKI, visible in the SSH account's context |
| Unlock | Intended file-based keychain unlocked for the job | Unlock that keychain; bounded lock timeout |
| Key access | Real `codesign` operation succeeds in SSH without a dialog | Narrow codesign access/partition list on the intended key |
| Provisioning | Per-target profile authorizes identity/bundle/entitlements/distribution | Correct target-specific profiles; portal access only if authorized |

Sources: [TN3161 identities/trust](https://developer.apple.com/documentation/technotes/tn3161-inside-code-signing-certificates), [TN3125 profiles](https://developer.apple.com/documentation/technotes/tn3125-inside-code-signing-provisioning-profiles), installed `man security`/`man codesign`. [Rendered security manual](https://keith.github.io/xcode-man-pages/security.1.html) is a secondary mirror; installed help wins.

`security find-identity` without a policy defaults to a different policy; use `-p codesigning`. The supplied discussion's `verify-cert -p ssl -s example.com` tests SSL/hostname/CT policy, not app code signing. For a leaf certificate, use the installed `security verify-cert` code-signing policy (`codeSign`) and inspect the chain; do not turn a certificate into a trusted root.

## Supplied threads: specific chain failure

- [Developer thread 690923](https://developer.apple.com/forums/thread/690923): September 2021, SSH build reports `unable to build chain to self-signed root` then `errSecInternalComponent`; GUI Terminal succeeds. Author's accepted workaround imports **WWDR G3 intermediate** into `/Library/Keychains/System.keychain` rather than only the ephemeral custom keychain. Root cause is not established by that anecdote.
- [Support thread 253761477](https://discussions.apple.com/thread/253761477): March 2022, SSH reports `CSSMERR_TP_NOT_TRUSTED`; partition-list attempt did not solve it. Author links the first thread as the solution.

Use these as evidence to inspect chain discovery, not a universal instruction to install G3. Match the actual leaf issuer and current [Apple PKI](https://www.apple.com/certificateauthority/). If required, an administrator may import the **public matching intermediate** into System under existing trust; no private signing key, arbitrary downloaded root, or `Always Trust` override belongs there by default.

## Dedicated CI keychain

1. Approve the exact Mac, dedicated non-admin account, identity, key-use permissions and search-list change. Use only a reviewed build revision and dependencies: jobs and tools running as the signing account can use its unlocked identity. Keep the existing default keychain and System Default trust.
2. Prefer an owner-provisioned signing identity or a reviewed credential integration that keeps passwords out of process arguments. **The unattended CLI example passes passwords as argv to `security`.** Use it only if the owner explicitly accepts this exposure on an isolated Mac with trusted local processes and no command recording. A CI masking rule does not protect process arguments. If the owner declines or isolation cannot be guaranteed, use the provisioned identity/integration instead.
3. For that CLI path, have the Mac's secret manager stage the approved single-identity `.p12` and two private single-line, newline-terminated password files (mode `0600`) in job-owned storage. Supply only their absolute paths as `P12_FILE`, `KC_PASSWORD_FILE` (fresh job keychain password), and `P12_PASSWORD_FILE`. Arrange provider teardown of those staged files on success or failure. Use a private, unrecorded job; keep password values out of source, environment exports, command templates, logs and chat. The setup subshell drops its shell-local values before any build step.
4. Reserve the account for the whole job, including probe/archive/export and cleanup. Every signing job on that host/account must take the same atomic lock in the account's private home; coordinate GUI, SSH and maintenance activity that does not take this lock. CI concurrency groups limited to a repository cannot protect the host's per-user search list. If the account cannot be reserved, use a separate account/host. Choose a positive, bounded `JOB_UNLOCK_SECONDS` for the expected job duration; the account lock remains held until cleanup regardless of the keychain unlock timeout.

Run the following in a fresh Bash job on the approved Mac, with Python 3 available. Keep the probe and archive/export in the same job shell and wait for dependent processes before exiting it:

```bash
set +x
set -euo pipefail
umask 077
: "${P12_FILE:?absolute path to job-staged PKCS12}"
: "${KC_PASSWORD_FILE:?absolute path to job-staged keychain password file}"
: "${P12_PASSWORD_FILE:?absolute path to job-staged PKCS12 password file}"
: "${JOB_UNLOCK_SECONDS:?authorized keychain unlock duration in seconds}"
if ! [[ $JOB_UNLOCK_SECONDS =~ ^[1-9][0-9]{0,4}$ ]]; then
    printf '%s\n' 'Set JOB_UNLOCK_SECONDS to a positive duration of at most five digits.' >&2
    exit 1
fi

JOB_DIR="$HOME/.remote-xcode-signing.lock"
if ! mkdir "$JOB_DIR"; then
    printf '%s\n' 'Cannot acquire the signing-account lock; check with the Mac operator.' >&2
    exit 1
fi
KEYCHAIN="$JOB_DIR/build.keychain-db"
SEARCH_SNAPSHOT="$JOB_DIR/search-list.before"
DEFAULT_SNAPSHOT="$JOB_DIR/default-keychain.before"
snapshot_ready=0

default_unchanged() {
    /usr/bin/security default-keychain -d user | cmp -s "$DEFAULT_SNAPSHOT" -
}

cleanup() {
    job_status=$?
    trap - EXIT
    trap '' INT TERM
    set +e
    cleanup_ok=1
    if [ -f "$KEYCHAIN" ]; then
        if ! default_unchanged || ! /usr/bin/security delete-keychain "$KEYCHAIN"; then
            /usr/bin/security lock-keychain "$KEYCHAIN" >/dev/null 2>&1
            cleanup_ok=0
        fi
    fi
    if (( snapshot_ready )) && ! {
        default_unchanged && /usr/bin/security list-keychains -d user | cmp -s "$SEARCH_SNAPSHOT" -
    }; then
        cleanup_ok=0
    fi
    if (( cleanup_ok )) && rm -rf "$JOB_DIR"; then
        exit "$job_status"
    fi
    printf '%s\n' 'Signing cleanup incomplete; account lock and private state retained for the Mac operator.' >&2
    if (( job_status == 0 )); then job_status=1; fi
    exit "$job_status"
}
trap cleanup EXIT
trap 'exit 130' INT
trap 'exit 143' TERM

/usr/bin/security default-keychain -d user > "$DEFAULT_SNAPSHOT"
/usr/bin/security list-keychains -d user > "$SEARCH_SNAPSHOT"
snapshot_ready=1

(
    set +a
    unset kc_password p12_password
    IFS= read -r kc_password < "$KC_PASSWORD_FILE"
    IFS= read -r p12_password < "$P12_PASSWORD_FILE"
    : "${kc_password:?empty keychain password}"
    : "${p12_password:?empty PKCS12 password}"
    /usr/bin/security create-keychain -p "$kc_password" "$KEYCHAIN"
    /usr/bin/security set-keychain-settings -lut "$JOB_UNLOCK_SECONDS" "$KEYCHAIN"
    /usr/bin/security unlock-keychain -p "$kc_password" "$KEYCHAIN"
    /usr/bin/security import "$P12_FILE" -k "$KEYCHAIN" -P "$p12_password" -T /usr/bin/codesign
    /usr/bin/security set-key-partition-list -S apple-tool:,apple: -s -k "$kc_password" "$KEYCHAIN"
)
unset P12_FILE KC_PASSWORD_FILE P12_PASSWORD_FILE

if ! default_unchanged; then
    printf '%s\n' 'Default keychain changed during setup; stop and have the operator inspect it.' >&2
    exit 1
fi
python3 - "$SEARCH_SNAPSHOT" "$KEYCHAIN" <<'PY'
import os, subprocess, sys
from pathlib import Path

command = ["/usr/bin/security", "list-keychains", "-d", "user"]
original = Path(sys.argv[1]).read_bytes()
if original != subprocess.check_output(command):
    raise SystemExit("User search list changed during setup; stop and have the operator inspect it.")
paths = []
for line in original.splitlines():
    quoted = line.strip()
    if not quoted.startswith(b'"/') or not quoted.endswith(b'"') or b'"' in quoted[1:-1]:
        raise SystemExit("Unexpected keychain path format; stop and have the operator inspect it.")
    paths.append(os.fsdecode(quoted[1:-1]))
subprocess.run([*command, "-s", sys.argv[2], *paths], check=True)
PY

/usr/bin/security find-identity -v -p codesigning "$KEYCHAIN"
# Continue with the approved signing probe, archive and export in this job shell.
```

The job keychain must hold only the intended identity: `-T /usr/bin/codesign` grants access to that tool and the partition-list command changes matching signing keys in this keychain. The `security` manual documents `apple:` for codesign; `-D` matches a key description, not necessarily the certificate's common name. Keep the unlock bounded and stage profile changes under the same account reservation.

[`delete-keychain`](https://keith.github.io/xcode-man-pages/security.1.html) removes the job's keychain and its search-list entry. Cleanup verifies the prior list and default instead of overwriting them with a snapshot. If state changed unexpectedly, cleanup exits unsuccessfully and retains the private lock directory for the operator. On SIGKILL or power loss, the directory remains; the operator must confirm the job and its children are gone, inspect the saved/current state, and remove only the stale job entry, keychain and lock after review. Keep all other jobs off the account until that review is complete.

## Prove private-key use

After selecting the intended valid identity's certificate SHA-1 fingerprint (not a password):

```bash
: "${SIGNING_IDENTITY:?selected certificate fingerprint}"
cp /usr/bin/true "$JOB_DIR/signing-probe"
codesign --force --sign "$SIGNING_IDENTITY" --keychain "$KEYCHAIN" "$JOB_DIR/signing-probe"
codesign --verify --strict --verbose=2 "$JOB_DIR/signing-probe"
```

Sign and verify only the disposable copy; leave the original system binary unchanged. This proves the selected private-key signing operation in the current SSH session, not iOS provisioning or deployment. Use Xcode and the reviewed per-target settings to sign the app and embedded targets.
