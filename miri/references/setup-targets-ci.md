# Setup, targets and CI

Source: [Miri README at 7ebe0ef](https://github.com/rust-lang/miri/blob/7ebe0efe1f45c251dce47bb0abbe183a356df886/README.md). The [nightly-2026-11-17 manifest](https://static.rust-lang.org/dist/2026-11-17/channel-rust-nightly.toml) ships Rust 1.102.0-nightly with Miri from Rust repository commit `5df8c02afdf6b882bc301442cea70f026e3d3974`. That component can lag behind Miri's own repository, so a flag from the newest README may be missing. This nightly passed the smoke controls on Linux x86-64; it is no reason to change a pin that works.

## Install

- Use [rustup](https://rust-lang.github.io/rustup/installation/index.html). `miri` and `rust-src` are components of the **host** toolchain.
- For a floating nightly, `rustup toolchain install nightly --allow-downgrade --profile minimal --component miri,rust-src` goes back to the newest date that has Miri. Record the resolved date.
- `cargo miri setup` builds a standard library for the interpreter. Run it as a separate step so that setup errors are not confused with test failures.
- Leave `MIRI_SYSROOT` and `MIRI_LIB_SRC` unset unless you manage your own sysroot.

## Select tests

```bash
cargo +nightly-2026-11-17 miri test --locked -p actual-package --lib
cargo +nightly-2026-11-17 miri test --locked -p actual-package --test actual-integration-test test_filter
cargo +nightly-2026-11-17 miri run --locked -p actual-package --bin actual-binary -- app-argument
```

For one exact unit test, pass its full path and then `-- --exact --nocapture`. A library run does not cover integration tests, doctests or other feature combinations.

## Other targets

```bash
cargo +nightly-2026-11-17 miri setup --target s390x-unknown-linux-gnu
cargo +nightly-2026-11-17 miri test --target s390x-unknown-linux-gnu
```

Miri interprets the target, so you need no cross-linker or emulator. Build scripts and native dependencies can still need one. Big-endian s390x finds byte-order mistakes; keep the expected values independent of the architecture.

Upstream tests Tier 1 targets and s390x. Support for system calls is best on Linux, similar on macOS and weaker on Windows. On Windows, `--target x86_64-unknown-linux-gnu` supports more APIs but does not check Windows-specific code.

## CI

```bash
rustup toolchain install nightly-2026-11-17 --profile minimal --component miri,rust-src
cargo +nightly-2026-11-17 miri setup
cargo +nightly-2026-11-17 miri test --locked
```

Use a separate job with a pinned nightly. Include the nightly, target, lockfile and flags in the cache key, and do not share the cache with native builds.

`cargo miri nextest run` is optional. It runs each test in its own process, so it can run in parallel and continue after UB. It does not find races between tests in one process, does not run doctests, and can recompile the crate for every test.
