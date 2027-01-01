# Verus setup, upgrades and Cargo

## Install

1. Download the asset for your OS and architecture from the [baseline release](https://github.com/verus-lang/verus/releases/tag/release/0.2026.12.27.fb52791) or a later weekly release. Do not use the rolling prerelease unless asked. `x86` in an asset name means x86-64.
2. Extract the whole archive and keep its files together. On macOS, follow the approval steps in [INSTALL.md](https://github.com/verus-lang/verus/blob/release/0.2026.12.27.fb52791/INSTALL.md) for this archive only; do not disable Gatekeeper.
3. Run `verus --version`. If it asks for a toolchain, install that exact one with `rustup toolchain install`. Do not change the project's default toolchain.
4. Put the release directory on `PATH` so that `cargo verus` works.

To build from source, follow that revision's [BUILD.md](https://github.com/verus-lang/verus/blob/release/0.2026.12.27.fb52791/BUILD.md): its Z3, then `cargo-make`, then `cargo make build` in `source/`. Older tutorials that use `vargo` do not apply.

## Changes after 0.2026.12.13

These appear in 0.2026.12.27 ([comparison](https://github.com/verus-lang/verus/compare/release/0.2026.12.13.c2ee748...release/0.2026.12.27.fb52791)).

- `integer_ring` lemmas must require `d != 0` for **every divisor** ([verus-lang/verus#3759](https://github.com/verus-lang/verus/pull/3759)). This was a warning, and it closes a soundness gap. A negative literal divisor also needs it, as in `-4int != 0`.
- `integer_ring` now limits Singular to 0.2 s per `rlimit` unit, so 2 s by default. It fails with `Singular did not finish within the time limit` instead of hanging ([verus-lang/verus#3778](https://github.com/verus-lang/verus/pull/3778)).
- Verification and compilation run in separate processes. This fixes `E0119` conflicting implementations from stateful macros such as `enum_dispatch`; `VERUS_ERASE_IN_PROCESS=1` restores the old behavior ([verus-lang/verus#3496](https://github.com/verus-lang/verus/pull/3496)).
- Hand-written `#[verifier::proof_block]` is rejected. An implementation of a method marked `impls_cannot_extend_spec` may no longer add `returns`.
- Newly accepted: destructuring assignment, and `Tracked(x)` or `Ghost(x)` parameters in `async fn`.
- `vstd` gained specifications for ASCII methods on `u8`, `filter_map`, several `checked_*` and `unchecked_*` methods, `abs_diff` and `bool::then_some`. Check for one before writing your own.

## Cargo

- New crate: `cargo verus new --bin my_app` or `--lib my_lib`.
- Existing crate: add the matching `vstd`, import `vstd::prelude::*`, and set this in **each** crate to verify ([guide](https://github.com/verus-lang/verus/blob/release/0.2026.12.27.fb52791/source/docs/guide/src/cargo_verus.md)):

  ```toml
  [package.metadata.verus]
  verify = true
  ```

- Guard ghost-only imports with `#[cfg(verus_only)]`, and declare that cfg in the `unexpected_cfgs` lint. Do not hide a difference in runtime behavior behind it.
- While iterating, `cargo verus focus -p my_crate` builds dependencies without verifying them again.
- For the final check of a workspace with a lockfile:

  ```bash
  cargo verus verify --workspace --locked --fwd-verus-args-to roots -- --no-cheating
  ```

  `roots` limits which crates receive the flags after `--`, not which crates are verified. It is needed because Verus rejects `--no-cheating` together with `--is-vstd` ([argument checks in 0.2026.12.27](https://github.com/verus-lang/verus/blob/release/0.2026.12.27.fb52791/source/rust_verify/src/config.rs#L903-L921)). Report which crates received the flag, and repeat for each feature and target combination that matters.
