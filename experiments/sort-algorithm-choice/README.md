# The built-in sort is always the fastest

## Hypothesis

The built-in sort is always the fastest.

## Method

Sort u32 arrays of 100, 10,000 and 1,000,000 values. Random input uses the v0.1 seed and sequence. Nearly sorted input swaps one adjacent pair every 100 positions. Reverse input is strictly descending. Compare Rust's default stable sort, sort_unstable, and stable blocked insertion sort. Insertion binary-searches sorted blocks, shifts within a block and splits blocks above 512 entries. This keeps the million-element trials practical. Each invocation restores a preallocated working array outside timing and validates output on the first warm-up. All allocation inside the sort itself is timed.

Rust Instant and Python perf_counter_ns measure wall time. One pilot invocation sets iterations for a target batch of 1 ms, then the harness warms each case for at least 15 ms total before sampling. GC is disabled for Python timing. Cases run in blocks. Ratios compare medians. Reference runs retain 30 timed samples per case after warm-up. Batch elapsed time is divided by its iteration count. Median is the middle of the normalized samples, p95 uses the nearest rank, and standard deviation uses the sample denominator N−1. The median confidence interval uses binomial order statistics at ≥95% nominal coverage assuming independent draws. Blocks and shared-host scheduling can make timing samples dependent. Every timed sample contributes.

Reference run started at `2026-12-04T09:30:41.133550+00:00`. The [raw results](results.json) contain every timed sample.

## Results

Speedup is the first variant median divided by the displayed variant median for each workload.

| Workload | Variant | Median | p95 | Stddev | 95% median CI | Speedup | Bytes |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Rust · 100 · random | sort | 529.575 ns | 991.706 ns | 1.389 µs | 520.846 ns – 626.061 ns | 1.000× | — |
| Rust · 100 · random | sort_unstable | 460.179 ns | 826.287 ns | 106.585 ns | 457.898 ns – 500.254 ns | 1.151× | — |
| Rust · 100 · random | Blocked insertion | 2.729 µs | 3.874 µs | 423.212 ns | 2.703 µs – 2.930 µs | 0.194× | — |
| Rust · 100 · nearly sorted | sort | 351.443 ns | 889.578 ns | 312.391 ns | 337.185 ns – 429.219 ns | 1.000× | — |
| Rust · 100 · nearly sorted | sort_unstable | 363.989 ns | 839.936 ns | 177.805 ns | 360.851 ns – 401.534 ns | 0.966× | — |
| Rust · 100 · nearly sorted | Blocked insertion | 2.260 µs | 2.907 µs | 259.654 ns | 2.230 µs – 2.377 µs | 0.155× | — |
| Rust · 100 · reverse | sort | 67.878 ns | 88.223 ns | 10.653 ns | 67.796 ns – 67.961 ns | 1.000× | — |
| Rust · 100 · reverse | sort_unstable | 53.639 ns | 64.519 ns | 4.635 ns | 53.609 ns – 57.427 ns | 1.265× | — |
| Rust · 100 · reverse | Blocked insertion | 2.915 µs | 3.940 µs | 333.497 ns | 2.859 µs – 3.122 µs | 0.023× | — |
| Rust · 10,000 · random | sort | 97.417 µs | 272.448 µs | 68.432 µs | 92.977 µs – 110.888 µs | 1.000× | — |
| Rust · 10,000 · random | sort_unstable | 90.271 µs | 159.578 µs | 23.894 µs | 85.170 µs – 99.151 µs | 1.079× | — |
| Rust · 10,000 · random | Blocked insertion | 599.174 µs | 842.823 µs | 90.097 µs | 584.032 µs – 633.707 µs | 0.163× | — |
| Rust · 10,000 · nearly sorted | sort | 83.671 µs | 98.506 µs | 4.955 µs | 82.367 µs – 86.243 µs | 1.000× | — |
| Rust · 10,000 · nearly sorted | sort_unstable | 75.711 µs | 447.260 µs | 120.898 µs | 74.281 µs – 83.151 µs | 1.105× | — |
| Rust · 10,000 · nearly sorted | Blocked insertion | 288.971 µs | 376.882 µs | 44.563 µs | 277.823 µs – 311.708 µs | 0.290× | — |
| Rust · 10,000 · reverse | sort | 3.945 µs | 5.867 µs | 666.988 ns | 3.679 µs – 4.172 µs | 1.000× | — |
| Rust · 10,000 · reverse | sort_unstable | 3.763 µs | 4.667 µs | 454.413 ns | 3.698 µs – 3.971 µs | 1.048× | — |
| Rust · 10,000 · reverse | Blocked insertion | 490.350 µs | 664.073 µs | 435.996 µs | 477.792 µs – 521.588 µs | 0.008× | — |
| Rust · 1,000,000 · random | sort | 20.614 ms | 24.947 ms | 4.079 ms | 20.101 ms – 21.256 ms | 1.000× | — |
| Rust · 1,000,000 · random | sort_unstable | 14.839 ms | 23.666 ms | 2.492 ms | 14.523 ms – 15.862 ms | 1.389× | — |
| Rust · 1,000,000 · random | Blocked insertion | 161.985 ms | 201.692 ms | 17.502 ms | 157.126 ms – 168.812 ms | 0.127× | — |
| Rust · 1,000,000 · nearly sorted | sort | 12.442 ms | 15.153 ms | 1.215 ms | 12.331 ms – 12.575 ms | 1.000× | — |
| Rust · 1,000,000 · nearly sorted | sort_unstable | 11.422 ms | 11.994 ms | 245.197 µs | 11.374 ms – 11.602 ms | 1.089× | — |
| Rust · 1,000,000 · nearly sorted | Blocked insertion | 46.375 ms | 55.752 ms | 5.284 ms | 45.384 ms – 47.586 ms | 0.268× | — |
| Rust · 1,000,000 · reverse | sort | 375.264 µs | 406.568 µs | 15.602 µs | 374.110 µs – 383.424 µs | 1.000× | — |
| Rust · 1,000,000 · reverse | sort_unstable | 359.926 µs | 383.204 µs | 14.087 µs | 350.419 µs – 364.250 µs | 1.043× | — |
| Rust · 1,000,000 · reverse | Blocked insertion | 56.600 ms | 61.285 ms | 5.546 ms | 56.415 ms – 57.125 ms | 0.007× | — |

## Verdict — IT DEPENDS

Rust · 100 · random: sort_unstable wins (stable / winner 1.15×). Rust · 100 · nearly sorted: sort wins (stable / winner 1.00×). Rust · 100 · reverse: sort_unstable wins (stable / winner 1.27×). Rust · 10,000 · random: sort_unstable wins (stable / winner 1.08×). Rust · 10,000 · nearly sorted: sort_unstable wins (stable / winner 1.11×). Rust · 10,000 · reverse: sort_unstable wins (stable / winner 1.05×). Rust · 1,000,000 · random: sort_unstable wins (stable / winner 1.39×). Rust · 1,000,000 · nearly sorted: sort_unstable wins (stable / winner 1.09×). Rust · 1,000,000 · reverse: sort_unstable wins (stable / winner 1.04×).

**Conditions.** Shared Linux VM (AMD EPYC 9V74 80-Core Processor, 3 available logical CPUs, 2 CPU quota, Linux-6.18.64-x86_64-with-glibc2.41) · rustc 1.91.1 (ed61e7d7e 2025-11-07) · CPython 3.12.14.

---

Made by PTS6845 — https://battingchart300.github.io
