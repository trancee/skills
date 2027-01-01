# xtool project configuration

`Package.swift` defines products and targets, `xtool.yml` the app bundle, and `.sourcekit-lsp/config.json` the editor target (`arm64-apple-ios`). Current fields: [bundle controls](https://xtool.sh/documentation/xtool/control).

```yaml
version: 1
bundleID: com.example.Hello
product: Hello
infoPath: Info.plist
iconPath: Resources/AppIcon.png
entitlementsPath: App.entitlements
resources:
  - Resources/GoogleServices-Info.plist
extensions:
  - product: HelloWidget
    infoPath: HelloWidget-Info.plist
```

- `bundleID` must be unique. `product` is the SwiftPM app product.
- `infoPath` is merged into the generated plist; it does not replace it.
- `resources` copies files to the root of the `.app`. Use it only for files that must be there. Everything else belongs in SwiftPM resources, read through `Bundle.module`.
- Sign in with Apple needs xtool 1.24.0+. NFC tag reading needs 1.25.0+.
- An extension is its own SwiftPM library product and target, and its plist names the extension point. See the [extension guide](https://xtool.sh/documentation/xtool/appex).

Other commands: `devices`, `install`, `uninstall`, `launch`, `auth`, `sdk`, `ds`. `xtool dev build` needs no device; `xtool dev` builds, signs, installs and runs.
