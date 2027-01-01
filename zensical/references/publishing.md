# Publishing, proxies and offline output

## Build and deploy

```sh
uv sync --locked
uv run zensical build --clean --strict
```

- Publish only `site_dir`. Do not reuse Zensical's build cache between CI runs; caching Python packages is fine.
- Never publish preview output. It contains drafts.
- The official Docker image's preview command is not a production server either.

## GitHub Pages

- Merge the workflow from `zensical new` into the existing CI, and keep only the real deploy branch.
- The repository's Pages source must be set to GitHub Actions. That setting, and the first deployment, need the owner's approval.
- Give `pages: write` and `id-token: write` only to the deploy job. Build pull requests without them, because macros and execution fences run code.
- Use `fetch-depth: 0` if the site uses git dates, authors or RSS.

GitLab can publish `site` directly through `pages.publish`, without moving it to `public`. Source: [publishing](https://zensical.org/docs/publish-your-site/).

## Preview behind a reverse proxy (0.1.3+)

```sh
zensical serve --dev-addr 0.0.0.0:8000 --external-origin https://docs.example.com
```

- Give scheme, host and optional port, **without** a path. Repeat the option for more origins.
- The proxy must forward `Host` and the WebSocket `Origin`, and support upgrades.
- For a path prefix, put the prefix in `site_url` and let the proxy forward it unchanged.
- This option does not authenticate anyone. Keep the port private. Without a remote proxy, keep the default loopback address.

Source: [preview](https://zensical.org/docs/usage/preview/).

## Offline files

Add `[project.plugins.offline]` (YAML: `plugins: [offline]`). It makes search work from `file://`, but does not make other dependencies local.

- Turn off instant navigation, analytics, the repository widget and comments. They use `fetch`, which fails on `file://`.
- Search loads `iframe-worker` from unpkg.com unless you ship it. Save the shim under `docs/js/` and register it:

```toml
[project.extra]
polyfills = ["js/iframe-worker-shim.js"]
```

- The file name must contain `iframe-worker`, or it is downloaded anyway.
- In TOML the plugin cannot be switched by an environment variable. In YAML use `enabled: !ENV [OFFLINE, false]`.
- Test by opening the files through `file://` with the network off. An HTTP preview does not test this.

Source: [offline](https://zensical.org/docs/setup/offline/).
