# JSON is fine, binary formats are not worth it

## Hypothesis

JSON is fine, binary formats are not worth it.

## Method

Encode and decode 10,000 deterministic (u32 identifier, signed i64 value, boolean) records. Rust uses compact serde_json objects and bincode 1.3.3 default serialization. Python uses compact UTF-8 JSON arrays and standard struct packing with little-endian <Iq? fixed-width records. Each format decodes to the same in-language record representation. Payload size counts encoded bytes. The language implementations use different schemas and the comparisons are within each language. The verdict treats a median time ratio of at least 1.10× in favor of binary or a payload reduction of at least 10% as a reason to consider binary.

Rust Instant and Python perf_counter_ns measure wall time. One pilot invocation sets iterations for a target batch of 1 ms, then the harness warms each case for at least 15 ms total before sampling. GC is disabled for Python timing. Cases run in blocks. Ratios compare medians. Reference runs retain 30 timed samples per case after warm-up. Batch elapsed time is divided by its iteration count. Median is the middle of the normalized samples, p95 uses the nearest rank, and standard deviation uses the sample denominator N−1. The median confidence interval uses binomial order statistics at ≥95% nominal coverage assuming independent draws. Blocks and shared-host scheduling can make timing samples dependent. Every timed sample contributes.

Reference run started at `2026-12-04T09:30:40.340308+00:00`. The [raw results](results.json) contain every timed sample.

## Results

Speedup is the first variant median divided by the displayed variant median for each workload.

| Workload | Variant | Median | p95 | Stddev | 95% median CI | Speedup | Bytes |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Rust · 10,000 · encode | JSON | 430.250 µs | 673.146 µs | 86.459 µs | 418.963 µs – 444.371 µs | 1.000× | 424,818 |
| Rust · 10,000 · encode | Binary | 34.756 µs | 45.749 µs | 7.960 µs | 33.466 µs – 35.683 µs | 12.379× | 130,008 |
| Rust · 10,000 · decode | JSON | 752.966 µs | 1.200 ms | 181.435 µs | 726.927 µs – 809.712 µs | 1.000× | 424,818 |
| Rust · 10,000 · decode | Binary | 64.520 µs | 94.801 µs | 9.514 µs | 62.831 µs – 69.431 µs | 11.670× | 130,008 |
| Python · 10,000 · encode | JSON | 1.505 ms | 2.224 ms | 452.512 µs | 1.454 ms – 1.619 ms | 1.000× | 204,818 |
| Python · 10,000 · encode | Binary | 1.770 ms | 2.127 ms | 139.805 µs | 1.720 ms – 1.826 ms | 0.851× | 130,000 |
| Python · 10,000 · decode | JSON | 1.870 ms | 2.577 ms | 216.218 µs | 1.841 ms – 1.936 ms | 1.000× | 204,818 |
| Python · 10,000 · decode | Binary | 488.202 µs | 517.632 µs | 40.611 µs | 476.920 µs – 489.469 µs | 3.829× | 130,000 |

## Verdict — BUSTED

Rust · 10,000 · encode · JSON / binary: 12.38×, 424,818 vs 130,008 bytes. Rust · 10,000 · decode · JSON / binary: 11.67×, 424,818 vs 130,008 bytes. Python · 10,000 · encode · JSON / binary: 0.85×, 204,818 vs 130,000 bytes. Python · 10,000 · decode · JSON / binary: 3.83×, 204,818 vs 130,000 bytes. A smaller payload or faster direction can justify binary when interoperability permits.

**Conditions.** Shared Linux VM (AMD EPYC 9V74 80-Core Processor, 3 available logical CPUs, 2 CPU quota, Linux-6.18.64-x86_64-with-glibc2.41) · rustc 1.91.1 (ed61e7d7e 2025-11-07) · CPython 3.12.14.

---

Made by PTS6845 — https://battingchart300.github.io
