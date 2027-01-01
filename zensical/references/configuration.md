# Configuration and authoring

## Paths

- In `zensical.toml`, settings go under `[project]`. In `mkdocs.yml` they stay at the root.
- `docs_dir`, `site_dir` and the theme's `custom_dir` are relative to the config file. `nav`, `extra_css` and `extra_javascript` are relative to `docs_dir`.
- `docs_dir = "."` is not supported. Keep `site_dir` outside the sources.
- `site_url` needs the full prefix, such as `https://example.github.io/project/`. Instant navigation, the sitemap and the 404 page depend on it.
- `site_dir` and `use_directory_urls` have no CLI flags.

Source: [basics](https://zensical.org/docs/setup/basics/).

## Navigation and hidden pages

| Setting | Build | Preview |
|---|---|---|
| `exclude_docs` | left out | left out |
| `draft_docs` | left out | included with a notice, not in automatic navigation |
| `not_in_nav` | built, searchable, in the sitemap | included, not in automatic navigation |

- Each takes a multiline **string**, not a list, with one gitignore-style pattern per line. A leading `/` means `docs_dir`. `!` reverses a match only within the same setting. `exclude_docs` wins over the others.
- None of these protects secrets.
- Explicit navigation in TOML: `nav = [{ "Guide" = "guide.md" }, { "API" = ["api/a.md"] }]`.
- Link to Markdown sources, such as `guide.md#verify-a-build`, not to HTML paths.

Sources: [file patterns](https://zensical.org/docs/setup/basics/#file-patterns), [navigation](https://zensical.org/docs/setup/navigation/).

## Markdown

- The dialect is Python Markdown, not CommonMark or GFM. Indent nested list content, admonitions and tabs by **four** spaces.
- `index.md` and `README.md` both become `index.html`. Having both in one directory is undefined.
- Extensions in TOML: `admonition = {}`, `pymdownx.tabbed.alternate_style = true`.
- Write an explicit H1. The navigation title and the page heading are not always derived the same way.
- Macros, execution fences and custom Python names run code during the build. Do not build untrusted content with secrets in the environment.

Sources: [Markdown](https://zensical.org/docs/authoring/markdown/), [extensions](https://zensical.org/docs/compatibility/markdown/python-markdown-extensions/).

## Theme and scripts

- `theme.variant = "classic"` looks like Material for MkDocs. `modern` is the other choice.
- With instant navigation, `DOMContentLoaded` fires only once. Use `document$.subscribe(...)`, and make the code safe to run again.
- Override blocks in `overrides/main.html` with `{{ super() }}` instead of copying `base.html`.
- Templates use MiniJinja, which cannot call arbitrary Python functions.

Source: [customization](https://zensical.org/docs/customization/).

## Validation and watching

- `invalid_links` and `invalid_link_anchors` are on by default, and `build --strict` exits 1 on them. Test a new gate once with a broken link.
- The checks for unresolved, unused and shadowed references and footnotes are deprecated in their current form and have known false results. Leave them off.
- Docs, theme, and configured snippets and macros are watched. Add other source directories to `watch`, including the real directories behind symlinks.

Sources: [validation](https://zensical.org/docs/setup/validation/), [0.1.8 CLI source](https://github.com/zensical/zensical/blob/v0.1.8/python/zensical/main.py).
