# Ethereum Verification Benchmark Paper

IEEE paper draft:

**Ethereum Verification Benchmark: Evaluating AI Agents on Lean 4 Proofs for Smart Contracts**

The manuscript reports the published v0.2 STRAT-50 comparison and describes the frozen, currently unscored v0.3 suite. Tables are generated from:

- benchmark manifests `v0.1`, `v0.2`, and `v0.3` in [`lfglabs-dev/ethereum-verification-benchmark`](https://github.com/lfglabs-dev/ethereum-verification-benchmark);
- the immutable `benchmark-v0.2-leaderboard.json` copied from the GitHub v0.2 release into `data/`.

## Build

Check out the benchmark at commit `e55a32204c659bce11a01ecaf78fcf4e1aa83518` beside this repository, then run:

```bash
make anonymous
make author
```

Or specify the checkout explicitly:

```bash
make check BENCHMARK_DIR=/path/to/ethereum-verification-benchmark
```

Outputs:

- `build/paper-anonymous.pdf`
- `build/paper-author.pdf`

Anonymous mode hides author metadata, acknowledgments, and direct repository identifiers. CI builds both PDFs and scans the anonymous PDF for direct identifiers.
