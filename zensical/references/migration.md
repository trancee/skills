# MkDocs and Material migration

Zensical reads `mkdocs.yml`, so both tools can build the same project. Keep the MkDocs deployment until the output matches, and write settings in YAML until then. Moving to TOML is optional.

```sh
zensical build -f mkdocs.yml --strict
```

Compare deep pages, anchors, navigation, search, API pages, redirects, scripts and canonical URLs. Source: [migration guide](https://zensical.org/docs/compatibility/mkdocs/migration/).

## What does not carry over

- `hooks` are unsupported. Run that step before the build.
- MkDocs plugins are never imported. Zensical reimplements some, and ignores the rest without a message.
- An unknown setting of a supported plugin is a config error. A setting listed as ignored is not.
- There is no `--theme`, `--site-dir`, `--use-directory-urls`, `gh-deploy` or `get-deps`.
- Set `theme.variant: classic` to keep Material's look and existing CSS.
- Template overrides should be based on Material 9.6.18 or later, which was adapted to MiniJinja.

## Plugins

Look up every configured plugin in the [plugin matrix](https://zensical.org/docs/compatibility/mkdocs/plugins/). Traps in it:

- **Several instances in TOML** need `[[project.plugins]]` arrays, and then every plugin must be in that array.
- **Package name as key:** `mkdocs-jupyter`, `mkdocs-autoapi`, `mkdocs-audio`, `mkdocs-nav-weight`.
- **macros:** `on_error_fail` is false by default, so the error text lands in the page and the build passes. Each page gets a new environment, so counters reset. Only `define_env` is called. Missing `include_yaml` files are ignored.
- **include-markdown:** `start`, `end`, `heading_offset`, `rewrite_relative_urls` and other per-tag arguments are ignored. Globs are unsupported.
- **awesome-nav:** no extended globs, and `not_in_nav` does not apply to its navigation.
- **git dates, authors, RSS:** a shallow clone gives wrong or missing data. Fetch the full history in CI.
- **rss `match_path`:** Rust regex, without lookaround or backreferences.
- **search:** only `enabled` and `separator` have an effect. The language comes from `theme.language`.
- **table-reader:** arguments must be Python literals, and files must be inside the project.
- **optimize:** PNG files need `pngquant` on `PATH`.
- **privacy:** `assets_fetch_dir` must be a relative path inside `site_dir`. The first build downloads everything again.
- **llmstxt `preprocess`:** the callable gets an HTML string, not a BeautifulSoup object.
- **mkdocstrings:** install `mkdocstrings-python`. Sources outside the project are not watched.
- **markdown-exec:** install `markdown-exec[ansi]`.
- **mike:** needs Zensical's compatible fork.
- **blog:** no custom Python callables.
- **minify:** handles only the files listed in `js_files` and `css_files`.
- **autoapi, api-autonav:** skip symlinks.
- **gen-files:** unsupported. Use one of the API plugins, or run the generator before the build. The documented `uvx mkdocs-gen-files` workaround needs `mkdocs.yml`.

## Notebooks (0.1.7+)

```sh
pip install "nbconvert>=7.2.9,<8" "jupytext>=1.13.8,<2"
pip install "ipykernel>=6,<8"   # only to execute notebooks
```

- The default `include` is `*.py`, `*.ipynb` and `*.md`, so Python files under `docs/` become pages. Narrow it.
- `execute` is false, so saved outputs are published. Check them for private data.
- `allow_errors` is **true**. Set it to false if a failing notebook must fail the build.
- Executed notebooks run with the build's permissions. Keep secrets out of that job.
