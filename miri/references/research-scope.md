# What a run shows

Source: [POPL 2026 page](https://plf.inf.ethz.ch/research/popl26-miri.html), *Miri: Practical Undefined Behavior Detection for Rust*, [DOI 10.1145/3776690](https://doi.org/10.1145/3776690). Only the abstract and the artifact record were read; the full PDF was not accessible.

- The abstract claims the first tool that finds **all de-facto UB in deterministic Rust programs**. Keep both qualifiers when you repeat it: the claim is about one execution, not about a library.
- It reports that more than 70% of the tests from over 100,000 libraries ran. That is a count of supported tests, not of sound libraries.
- Soundness means that **no** safe caller can cause UB. Tests, seeds and targets cannot show this.
- To reproduce the paper, use the [Zenodo artifact](https://zenodo.org/records/17334726), which is pinned to **nightly-2025-10-10**. A current Miri is a different tool version. The logs expand to about 43 GB, and a new crates.io run will differ.
