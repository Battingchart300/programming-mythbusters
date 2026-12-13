# Release optimisation changes nothing

## Hypothesis

Release optimisation changes nothing.

## Method

Call the unmodified v0.1 sort and sieve on their original million-element workloads. Rust uses explicit Cargo profiles with opt-level=0 (dev, debug assertions and overflow checks enabled) and opt-level=2 (release-derived). The comparison covers both profile optimization and check settings. CPython runs both functions under normal and -O interpreters as a secondary comparison. Python -O removes assertions and __debug__ branches, and neither is timed here. A median change of at least 10% is considered material for this verdict.

Rust Instant and Python perf_counter_ns measure wall time. One pilot invocation sets iterations for a target batch of 1 ms, then the harness warms each case for at least 15 ms total before sampling. GC is disabled for Python timing. Cases run in blocks. Ratios compare medians. Reference runs retain 30 timed samples per case after warm-up. Batch elapsed time is divided by its iteration count. Median is the middle of the normalized samples, p95 uses the nearest rank, and standard deviation uses the sample denominator N−1. The median confidence interval uses binomial order statistics at ≥95% nominal coverage assuming independent draws. Blocks and shared-host scheduling can make timing samples dependent. Every timed sample contributes.

Reference run started at `2026-12-04T09:29:42.424290+00:00`. The [raw results](results.json) contain every timed sample.

## Results

Speedup is the first variant median divided by the displayed variant median for each workload.

| Workload | Variant | Median | p95 | Stddev | 95% median CI | Speedup | Bytes |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Rust · 1,000,000 · sort | Rust −O0 | 687.804 ms | 805.560 ms | 50.736 ms | 668.254 ms – 709.174 ms | 1.000× | — |
| Rust · 1,000,000 · sort | Rust −O2 | 22.913 ms | 29.088 ms | 4.179 ms | 22.487 ms – 23.855 ms | 30.018× | — |
| Rust · 1,000,000 · sieve | Rust −O0 | 72.439 ms | 93.919 ms | 6.787 ms | 72.179 ms – 72.884 ms | 1.000× | — |
| Rust · 1,000,000 · sieve | Rust −O2 | 2.861 ms | 3.540 ms | 262.021 µs | 2.793 ms – 3.084 ms | 25.321× | — |
| Python · 1,000,000 · sort | Normal Python | 395.788 ms | 469.888 ms | 36.797 ms | 385.757 ms – 409.464 ms | 1.000× | — |
| Python · 1,000,000 · sort | Python −O | 407.998 ms | 477.958 ms | 37.707 ms | 390.348 ms – 425.796 ms | 0.970× | — |
| Python · 1,000,000 · sieve | Normal Python | 78.065 ms | 107.103 ms | 11.588 ms | 77.056 ms – 90.088 ms | 1.000× | — |
| Python · 1,000,000 · sieve | Python −O | 73.487 ms | 81.545 ms | 7.287 ms | 72.824 ms – 74.270 ms | 1.062× | — |

## Verdict — BUSTED

Rust · 1,000,000 · sort · baseline / optimized: 30.02×. Rust · 1,000,000 · sieve · baseline / optimized: 25.32×. Python · 1,000,000 · sort · baseline / optimized: 0.97×. Python · 1,000,000 · sieve · baseline / optimized: 1.06×.

**Conditions.** Shared Linux VM (AMD EPYC 9V74 80-Core Processor, 3 available logical CPUs, 2 CPU quota, Linux-6.18.64-x86_64-with-glibc2.41) · rustc 1.91.1 (ed61e7d7e 2025-11-07) · CPython 3.12.14.

---

Made by PTS6845 — https://battingchart300.github.io
