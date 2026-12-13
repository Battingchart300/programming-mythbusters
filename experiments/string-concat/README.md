# Joining strings with + is always slow

## Hypothesis

Joining strings with + is always slow.

## Method

Build 10,000, 100,000 and 1,000,000 bytes of ASCII from identical prebuilt 20-byte fragments. Rust compares owned String + &str, join, push_str with default capacity, and push_str with preallocated final capacity. Python compares local-variable + and str.join. Both implementations can reuse the accumulator in some situations. All timed paths build the complete string.

Rust Instant and Python perf_counter_ns measure wall time. One pilot invocation sets iterations for a target batch of 1 ms, then the harness warms each case for at least 15 ms total before sampling. GC is disabled for Python timing. Cases run in blocks. Ratios compare medians. Reference runs retain 30 timed samples per case after warm-up. Batch elapsed time is divided by its iteration count. Median is the middle of the normalized samples, p95 uses the nearest rank, and standard deviation uses the sample denominator N−1. The median confidence interval uses binomial order statistics at ≥95% nominal coverage assuming independent draws. Blocks and shared-host scheduling can make timing samples dependent. Every timed sample contributes.

Reference run started at `2026-12-04T09:30:39.527510+00:00`. The [raw results](results.json) contain every timed sample.

## Results

Speedup is the first variant median divided by the displayed variant median for each workload.

| Workload | Variant | Median | p95 | Stddev | 95% median CI | Speedup | Bytes |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Rust · 10,000 · concat | + loop | 1.788 µs | 1.827 µs | 20.626 ns | 1.787 µs – 1.798 µs | 1.000× | — |
| Rust · 10,000 · concat | join | 1.645 µs | 1.880 µs | 104.577 ns | 1.640 µs – 1.654 µs | 1.087× | — |
| Rust · 10,000 · concat | push_str | 1.765 µs | 1.991 µs | 75.003 ns | 1.765 µs – 1.765 µs | 1.013× | — |
| Rust · 10,000 · concat | Reserved push_str | 1.675 µs | 1.702 µs | 13.388 ns | 1.671 µs – 1.678 µs | 1.068× | — |
| Rust · 100,000 · concat | + loop | 22.657 µs | 23.880 µs | 2.010 µs | 22.177 µs – 22.876 µs | 1.000× | — |
| Rust · 100,000 · concat | join | 17.567 µs | 18.801 µs | 385.734 ns | 17.550 µs – 17.779 µs | 1.290× | — |
| Rust · 100,000 · concat | push_str | 21.228 µs | 22.461 µs | 538.016 ns | 20.773 µs – 21.491 µs | 1.067× | — |
| Rust · 100,000 · concat | Reserved push_str | 16.533 µs | 18.787 µs | 720.332 ns | 16.462 µs – 16.666 µs | 1.370× | — |
| Rust · 1,000,000 · concat | + loop | 181.243 µs | 206.769 µs | 8.616 µs | 179.808 µs – 182.632 µs | 1.000× | — |
| Rust · 1,000,000 · concat | join | 171.643 µs | 182.357 µs | 10.784 µs | 161.666 µs – 173.981 µs | 1.056× | — |
| Rust · 1,000,000 · concat | push_str | 166.847 µs | 195.662 µs | 10.340 µs | 166.500 µs – 168.486 µs | 1.086× | — |
| Rust · 1,000,000 · concat | Reserved push_str | 165.559 µs | 175.455 µs | 7.606 µs | 155.977 µs – 165.865 µs | 1.095× | — |
| Python · 10,000 · concat | + loop | 18.112 µs | 23.099 µs | 2.161 µs | 17.936 µs – 18.416 µs | 1.000× | — |
| Python · 10,000 · concat | join | 2.501 µs | 3.372 µs | 266.973 ns | 2.486 µs – 2.544 µs | 7.243× | — |
| Python · 100,000 · concat | + loop | 139.667 µs | 175.480 µs | 14.992 µs | 132.360 µs – 146.491 µs | 1.000× | — |
| Python · 100,000 · concat | join | 24.287 µs | 31.119 µs | 2.327 µs | 23.608 µs – 24.470 µs | 5.751× | — |
| Python · 1,000,000 · concat | + loop | 1.377 ms | 1.742 ms | 145.274 µs | 1.343 ms – 1.423 ms | 1.000× | — |
| Python · 1,000,000 · concat | join | 243.952 µs | 309.060 µs | 26.042 µs | 238.493 µs – 253.974 µs | 5.645× | — |

## Verdict — IT DEPENDS

Rust · 10,000 · concat · + / join: 1.09×. Rust · 100,000 · concat · + / Reserved push_str: 1.37×. Rust · 1,000,000 · concat · + / Reserved push_str: 1.09×. Python · 10,000 · concat · + / join: 7.24×. Python · 100,000 · concat · + / join: 5.75×. Python · 1,000,000 · concat · + / join: 5.65×.

**Conditions.** Shared Linux VM (AMD EPYC 9V74 80-Core Processor, 3 available logical CPUs, 2 CPU quota, Linux-6.18.64-x86_64-with-glibc2.41) · rustc 1.91.1 (ed61e7d7e 2025-11-07) · CPython 3.12.14.

---

Made by PTS6845 — https://battingchart300.github.io
