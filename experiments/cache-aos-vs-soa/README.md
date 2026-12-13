# Data layout in memory does not matter

## Hypothesis

Data layout in memory does not matter.

## Method

Sum field zero over 1,000,000 Rust records, each with eight u64 fields. Array-of-structs visits one field at a 64-byte stride. Struct-of-arrays visits contiguous 8-byte values. Construction is outside timing. Both inputs carry the same values. Contiguous access uses more of each cache line and can enable vectorization. Cache counters are not measured.

Rust Instant and Python perf_counter_ns measure wall time. One pilot invocation sets iterations for a target batch of 1 ms, then the harness warms each case for at least 15 ms total before sampling. GC is disabled for Python timing. Cases run in blocks. Ratios compare medians. Reference runs retain 30 timed samples per case after warm-up. Batch elapsed time is divided by its iteration count. Median is the middle of the normalized samples, p95 uses the nearest rank, and standard deviation uses the sample denominator N−1. The median confidence interval uses binomial order statistics at ≥95% nominal coverage assuming independent draws. Blocks and shared-host scheduling can make timing samples dependent. Every timed sample contributes.

Reference run started at `2026-12-04T09:30:40.815331+00:00`. The [raw results](results.json) contain every timed sample.

## Results

Speedup is the first variant median divided by the displayed variant median for each workload.

| Workload | Variant | Median | p95 | Stddev | 95% median CI | Speedup | Bytes |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Rust · 1,000,000 · sum | Array of structs | 1.957 ms | 2.144 ms | 91.362 µs | 1.936 ms – 1.995 ms | 1.000× | — |
| Rust · 1,000,000 · sum | Struct of arrays | 78.061 µs | 85.814 µs | 3.099 µs | 77.983 µs – 78.178 µs | 25.070× | — |

## Verdict — BUSTED

For 1,000,000 eight-field records, array-of-structs / struct-of-arrays median: 25.07×.

**Conditions.** Shared Linux VM (AMD EPYC 9V74 80-Core Processor, 3 available logical CPUs, 2 CPU quota, Linux-6.18.64-x86_64-with-glibc2.41) · rustc 1.91.1 (ed61e7d7e 2025-11-07) · CPython 3.12.14.

---

Made by PTS6845 — https://battingchart300.github.io
