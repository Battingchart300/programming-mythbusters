# Programming Mythbusters v0.2.0

A local benchmark lab for testing programming claims. Each experiment ships with
the complete set of timed samples, a results table, and a verdict scoped to the
measured hardware, language versions, and workloads.

| Experiment | Workloads | Raw data |
| --- | --- | --- |
| [Rust is always faster than Python](experiments/rust-vs-python-speed/README.md) | Sort 1 million integers and count primes through 1 million | [results.json](experiments/rust-vs-python-speed/results.json) |
| [Binary search is always better than linear search](experiments/binary-vs-linear-search/README.md) | Four lookup positions over 45 array sizes | [results.json](experiments/binary-vs-linear-search/results.json) |
| [Parallelization always makes a program faster](experiments/parallel-always-faster/README.md) | Exact sums of squares in Rust and Python with sequential, reused pool, and fresh pool execution | [results.json](experiments/parallel-always-faster/results.json) |
| [Linked list vs. array](experiments/linked-list-vs-array/README.md) | Front edits and traversal in Rust and Python | [results.json](experiments/linked-list-vs-array/results.json) |
| [Recursion vs. iteration](experiments/recursion-vs-iteration/README.md) | Fibonacci, factorial and balanced trees | [results.json](experiments/recursion-vs-iteration/results.json) |
| [Hash map complexity](experiments/hashmap-always-o1/README.md) | Ordinary and collision-heavy lookup vs. linear scan | [results.json](experiments/hashmap-always-o1/results.json) |
| [Compiler optimization](experiments/compiler-opt-matters/README.md) | Rust −O0/−O2 and Python normal/−O | [results.json](experiments/compiler-opt-matters/results.json) |
| [String concatenation](experiments/string-concat/README.md) | Build 10 KB, 100 KB and 1 MB strings | [results.json](experiments/string-concat/results.json) |
| [JSON vs. binary](experiments/json-vs-binary/README.md) | Time and bytes for encode and decode | [results.json](experiments/json-vs-binary/results.json) |
| [Array vs. struct of arrays](experiments/cache-aos-vs-soa/README.md) | Sum one field in one million records | [results.json](experiments/cache-aos-vs-soa/results.json) |
| [Sort algorithm choice](experiments/sort-algorithm-choice/README.md) | Stable, unstable and blocked insertion sort | [results.json](experiments/sort-algorithm-choice/results.json) |

## Set up once

Use CPython 3.12+ and a native Rust build toolchain. The checked-in toolchain
file selects Rust 1.91.1, rustfmt and Clippy. On Linux, install a C linker
(e.g. via `build-essential`). On Windows 11, use the Rust MSVC toolchain and
the Visual Studio Build Tools C++ workload with a Windows SDK.

**Linux**

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
cargo fetch --locked
```

**Windows PowerShell**

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
cargo fetch --locked
```

Dependency setup can download the pinned packages, crates and toolchain. To
prepare an offline computer, transfer a pre-fetched Cargo cache and an installed
matching Rust toolchain for that OS and architecture. For Python, prepare a
wheelhouse on a connected machine using `python -m pip download -d wheelhouse -r
requirements.txt`, then install with `python -m pip install --no-index
--find-links wheelhouse -r requirements.txt` on the offline machine.

## Run offline

From the repository root, use the virtual environment's Python.

```sh
.venv/bin/python run_all.py --machine-class "Linux desktop"
```

```powershell
.\.venv\Scripts\python.exe run_all.py --machine-class "Windows 11 desktop"
```

The runner uses locked, offline Cargo commands. It runs one harness at a
time and regenerates results, experiment READMEs and the static site. Add
`--only <myth-slug>` for one experiment. The default pool size for the
parallelism myth is two workers. Use `--workers N` to change it.

```sh
python run_all.py --only sort-algorithm-choice --machine-class "Linux desktop"
python run_all.py --quick --check-regressions
```

Quick mode measures 10 samples per case for development and CI. It stores
results separately in `target/mythbusters-quick/`. The optional regression
check warns when a quick median exceeds the corresponding committed median
by more than 15%. Hosted runner variation can trigger these warnings.

Open [site/index.html](site/index.html) from disk. Each myth has a results
page with an inline SVG chart. Regenerate all pages from saved measurements
with `python generate_site.py` using the standard library. The `site/`
directory can also be deployed as a GitHub Pages artifact.

## How to read the results

- **Median** is the middle sample. **p95** is the nearest-rank 95th
  percentile. **Stddev** is sample standard deviation with denominator N−1.
  A normalized sample divides a timed batch by its iteration count. For
  short operations, p95 describes batch averages.
- **95% median CI** is a distribution-free binomial order-statistic interval
  with at least 95% nominal coverage for independent draws. Separate case
  blocks, thermal drift and scheduling can introduce dependence. Small
  gaps or overlapping intervals merit caution.
- **Speedup** divides the first variant median by the displayed variant
  median for a workload. A factor above 1× favors the displayed variant.
- **CONFIRMED** means the claim holds within its measured scope.
  **BUSTED** means the study provides evidence against it under the stated
  conditions. **IT DEPENDS** means the outcome changes with the workload or
  execution conditions.
- Reference files retain all 30 timed samples per case. v0.1 raw files and
  experiment READMEs are preserved. The site calculates their intervals from
  those original samples. New runs log their machine fingerprint and
  confidence intervals directly.
- CI numbers are indicative only. A 30-sample local run is the reference for
  its machine. The included datasets were measured on a shared Linux VM.

See [CONTRIBUTING.md](CONTRIBUTING.md) for the proposal template and
[CHANGELOG.md](CHANGELOG.md) for release history.

## Checks

```sh
cargo test --locked --offline
cargo clippy --locked --offline --all-targets -- -D warnings
cargo fmt --check
python -m pytest --benchmark-disable
python run_all.py
```

## License

[MIT](LICENSE)

Made by PTS6845 — https://battingchart300.github.io
