# Programming Mythbusters v0.1.0

A local benchmark lab for testing programming claims. Each experiment ships with
the complete set of timed samples, a results table, and a verdict scoped to the
measured hardware, language versions, and workloads.

| Experiment | Workloads | Raw data |
| --- | --- | --- |
| [Rust is always faster than Python](experiments/rust-vs-python-speed/README.md) | Sort 1 million integers and count primes through 1 million | [results.json](experiments/rust-vs-python-speed/results.json) |
| [Binary search is always better than linear search](experiments/binary-vs-linear-search/README.md) | Four lookup positions over 45 array sizes | [results.json](experiments/binary-vs-linear-search/results.json) |
| [Parallelization always makes a program faster](experiments/parallel-always-faster/README.md) | Exact sums of squares in Rust and Python with sequential, reused pool, and fresh pool execution | [results.json](experiments/parallel-always-faster/results.json) |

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

The runner uses locked, offline Cargo commands. It runs one benchmark harness
at a time on the same machine and replaces the three `results.json` files,
their experiment READMEs and the generated verdict page. The default pool size
is two workers in each language. Use `--workers N` to test a different pool size.
Run plugged in with a consistent power plan and minimal background load.
Record the machine class via `--machine-class` so it appears in the verdicts.

Open [site/index.html](site/index.html) directly in a browser. Regenerate it
from the saved measurements with `python generate_site.py` without executing
benchmarks or installing Python packages. The `site/` directory is ready to copy
as the artifact for a GitHub Pages deployment. Its HTML and CSS work directly
from disk with no script, remote assets, or server.

## Measurement protocol

- Criterion.rs uses the release benchmark profile, a 100 ms warm-up, a 100 ms
  target window and 30 flat samples. Each sample records elapsed nanoseconds and
  loop iterations. The displayed statistics use the sample's elapsed time per
  iteration, so Criterion p95 is over batch averages, especially important for
  tiny search operations.
- pytest-benchmark uses a monotonic wall timer, three warm-up rounds and 30
  measured single-invocation rounds per case, with GC disabled during timing.
  Warm-ups and correctness checks are outside the timed sample set.
- Both reports use the median, nearest-rank p95, and sample standard deviation
  on the 30 normalized timings. Every timed sample is retained in order.
  No outlier exclusions or best-run selection are applied.
- A speedup above 1× favors Rust, binary search, or the specified parallel
  mode, respectively. Speedups compare medians. Benchmark variants run in
  blocks. Search pairs alternate order and parallel methods rotate by input
  size. Rust runs before Python. Fixed ordering and machine load can introduce
  drift, and close ratios can reverse between sessions. The results describe
  the measured run and do not establish statistical significance.
- The language comparison uses a predeclared practical threshold of within
  10% or 1 ms of Rust's median. Whether the gap matters ultimately depends
  on an application's per-call budget and call frequency.
- **CONFIRMED** means the contender wins every measured comparison.
  **IT DEPENDS** means some comparisons favor the contender and others do not.
  **BUSTED** means the contender wins none. Verdicts apply to the stated
  environment and input cases. A finite benchmark cannot establish “always.”

The ZIP includes a full reference run on a shared Linux VM, with CPU quota and
versions recorded in each file. A local run on your hardware is the reference
for that hardware. The PR workflow runs on Ubuntu and Windows and uploads
indicative data separately for each platform.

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
