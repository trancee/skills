# Remote archive and export

Run everything as the signing account, in the shell that holds the keychain lock from [keychains-trust.md](keychains-trust.md).

## Select Xcode

```bash
export DEVELOPER_DIR=/Applications/Xcode.app/Contents/Developer
xcodebuild -version
xcodebuild -help
```

- Set `DEVELOPER_DIR` per process. Do not run `xcode-select` on a shared Mac.
- First launch and license acceptance need an administrator once.
- Xcode 27.2 and 27.3 need macOS 26.6 or later ([system requirements](https://developer.apple.com/xcode/system-requirements/)).
- Xcode 27.3 is also offered as an `.aea` archive, extracted with `archiveutil extractXcodeAEA`. It is the last release with an `.xip`, so scripts that only handle `.xip` will break ([release notes](https://developer.apple.com/documentation/xcode-release-notes/xcode-27_3-release-notes)).
- Xcode 27.2 adds a JSON project format, `.xcproj`. Earlier Xcode 27 versions open it too, but tools that parse `.pbxproj` may not. This skill's inspector reads build settings, not project files.

## Discover settings

Use either `-workspace` or `-project`. The scheme must be shared.

```bash
xcodebuild -list -json -workspace MyApp.xcworkspace
xcodebuild -showBuildSettings -json -workspace MyApp.xcworkspace \
  -scheme MyApp -configuration Release -destination 'generic/platform=iOS' \
  > remote-settings.json
```

Keep that JSON private; it can contain project secrets. The inspector prints only known fields.

## Profiles

- Every app and extension target needs its own profile. Setting `PROVISIONING_PROFILE_SPECIFIER` globally gives the app's profile to extensions.
- Xcode may read `~/Library/Developer/Xcode/UserData/Provisioning Profiles` or the older `~/Library/MobileDevice/Provisioning Profiles`. Check which one the selected Xcode uses; do not fill both blindly. Delete only the files this job added.
- Check team, bundle ID, certificate, expiry, entitlements, method and device UDIDs. An App Store profile cannot install on a local device.
- `security cms -D -i PROFILE` decodes a profile for diagnosis. The format is not a stable API ([TN3125](https://developer.apple.com/documentation/technotes/tn3125-inside-code-signing-provisioning-profiles)).

## Archive

Build only reviewed code: build scripts run as the signing user and can use the unlocked key.

```bash
: "${OUT:?absolute unique artifact directory outside the private keychain temp directory}"
: "${WORKSPACE:?workspace path on the Mac}"
: "${SCHEME:?discovered shared scheme}"
xcodebuild -workspace "$WORKSPACE" -scheme "$SCHEME" \
  -configuration Release -destination 'generic/platform=iOS' \
  -derivedDataPath "$OUT/DerivedData" \
  -archivePath "$OUT/MyApp.xcarchive" \
  -resultBundlePath "$OUT/archive.xcresult" \
  archive
```

The result bundle path must not exist yet. Never use `CODE_SIGNING_ALLOWED=NO` to get past a signing error.

## Automatic provisioning

Only with permission to change the Apple account: `-allowProvisioningUpdates` can create profiles, app IDs and certificates, and `-allowProvisioningDeviceRegistration` registers devices. Authenticate with an account already signed in to Xcode, or with `-authenticationKeyPath PATH.p8 -authenticationKeyID ID -authenticationKeyIssuerID ISSUER`.

A `.p8` key authenticates to Apple's services. It does not sign the app.

## Export

Copy [ExportOptions.plist](../assets/ExportOptions.plist) and fill in team, method and one profile per bundle ID. `destination=export` keeps the result local. Current methods are `app-store-connect`, `release-testing`, `debugging` and `enterprise`; check `xcodebuild -help`.

```bash
xcodebuild -exportArchive -archivePath "$OUT/MyApp.xcarchive" \
  -exportPath "$OUT/export" -exportOptionsPlist "$EXPORT_OPTIONS"
```

Export signs again, so keep the keychain and profiles in place until it ends.

## Check the result

- Keep the exit status of `xcodebuild` itself. With a formatter or `tee`, use `pipefail`.
- Unzip the IPA into a throwaway directory, then:

```bash
codesign --verify --deep --strict --verbose=2 Payload/MyApp.app
codesign --display --verbose=4 --entitlements :- Payload/MyApp.app
```

- Repeat the second command for each extension. Compare team, bundle ID, entitlements and embedded profile with the plan. `--deep` is for verifying; do not sign with it.
- Copy back only the IPA, archive, result bundle and reviewed logs. Leave keychains, `.p12`, `.p8` and snapshots on the Mac.
