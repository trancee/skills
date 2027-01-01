---
name: zensical
description: "Builds Zensical sites. Use for install, zensical.toml/mkdocs.yml, navigation, Markdown, themes, MkDocs/Material migration, preview or static publishing. Don't use for prose or other generators."
compatibility: "Zensical 0.1.8 beta baseline; Python 3.11+ with pip or uv and a supported platform wheel. Browser needed for rendered-site verification. Docker is an optional build/preview route. uv symlink installation mode is unsupported. Hosting requires a separate static-site service."
metadata:
  category: "documentation"
  author: "Philipp Grosswiler"
  tags: "technical-documentation"
  source: "https://zensical.org/docs/get-started/"
  sourceVersion: "zensical/zensical v0.1.8@458f6a9d914b84995db54d67bda55c89edbe5668; official MkDocs plugin matrix and CLI source"
  createdBy: "github-copilot/gpt-6.1-sol"
  createdAt: "2026-11-01T13:01:43+01:00"
  updatedBy: "github-copilot/claude-opus-5.6"
  updatedAt: "2027-01-01T16:02:43+01:00"
---

# Zensical

## Purpose

Configure, migrate, preview and publish a Zensical site, and catch features that are dropped without an error.

## Prerequisites

Python 3.11+ with pip or uv and a platform wheel. Rust is not needed. uv's symlink link mode is unsupported. Docker is optional.

## Limitations

The 0.1 series is a beta. `serve` is a preview server, not production hosting. A strict build does not check external links, plugin support or rendering. Use `diataxis` for the structure and prose of the docs.

## Install and build

```sh
python3 -m venv .venv
.venv/bin/python -m pip install "zensical==0.1.8"
.venv/bin/zensical build --clean --strict
.venv/bin/zensical serve -a 127.0.0.1:8000
```

With uv, run `uv add --dev "zensical==0.1.8"`, then `uv run zensical build --clean --strict`.

There are only three commands: `new`, `build` and `serve`. `zensical new <dir>` also writes a GitHub Pages workflow that deploys; read it before you push. It fails if `zensical.toml` exists and leaves other existing files alone.

## Starter site

Copy [zensical.toml](assets/zensical.toml) to the project root, [index.md](assets/index.md) and [guide.md](assets/guide.md) to `docs/`, and [extra.css](assets/extra.css) to `docs/stylesheets/`. Replace the sample `site_url`. [mkdocs.yml](assets/mkdocs.yml) is the YAML version, with the classic theme and a redirect.

- Paths, navigation, drafts, Markdown, theme, validation: [configuration](references/configuration.md)
- MkDocs or Material sites, and **any plugin**: [migration](references/migration.md)
- CI, hosting, proxies, offline files: [publishing](references/publishing.md)

## Silent traps

- **Unsupported plugins are ignored**, even with `--strict`. So are settings that the plugin matrix marks as ignored. Check each needed feature in the output.
- **`serve --strict` checks nothing.** It prints "Strict mode is currently unsupported". Use `build --strict`.
- **A stray `zensical.toml` wins over `mkdocs.yml`.** The lookup order is `zensical.toml`, `mkdocs.yml`, `mkdocs.yaml`. Pass `-f` when both exist.
- **Stale output.** The build cache can survive an upgrade. Use `--clean` in CI and after upgrades.
- **Navigation typos.** An entry that matches no page can be treated as a URL, and the build passes.
- **`not_in_nav` hides nothing.** The page is still built, searchable and in the sitemap.

## Version boundaries

| Version | Change |
|---|---|
| 0.1.0 | Beta begins, planned for three months before stable. |
| 0.1.1 | `meta-descriptions` plugin. The preview server validates hosts and WebSocket origins. |
| 0.1.2 | `llmstxt` supports `preprocess`. |
| 0.1.3 | `git-revision-date-localized`, and `serve --external-origin` for reverse proxies. |
| 0.1.4 | Fixes revision dates and edit links on Windows. |
| 0.1.5 | `git-authors`. Fixes an endless rebuild when editors replace files atomically. |
| 0.1.6 | Reports missing images, so a strict build can newly fail. Relative `nav` paths are normalized as in MkDocs. The Docker image has git and pngquant. |
| 0.1.7 | `mkdocs-jupyter` runs natively. RSS warns on shallow clones. |
| 0.1.8 | `optimize` also works in `serve`. `poster` URLs of videos are handled. Math blocks end at blank lines during reference checks. |

Source: [releases](https://github.com/zensical/zensical/releases).
