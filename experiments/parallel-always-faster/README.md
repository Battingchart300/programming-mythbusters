# Parallelization always makes a program faster

## Hypothesis

Parallelization always makes a program faster.

## Method

Sum i² for every integer i in [0, N) with exact arithmetic (Rust u128, Python int), at 100,000, 1,000,000 and 10,000,000 elements. Rust black-boxes each input value to prevent a closed-form compiler substitution. Both parallel implementations split the range into equal contiguous chunks, one per worker, and reduce the partial sums. Python multiprocessing uses spawn on both platforms. Reused pools include dispatch, work and reduction. Fresh pools also include worker startup and shutdown on each invocation. Chunk bounds are precomputed. Method order rotates by size. Because each method runs in a separate block, check the timing spread before generalizing a wall-clock speedup, especially when it exceeds the worker count.

Each case has 30 timed samples after warm-up. Criterion uses flat sampling with a 100 ms warm-up and a 100 ms target measurement window. Its sample time is divided by the recorded iteration count. pytest-benchmark uses three warm-up rounds and 30 one-iteration rounds with GC disabled during timing. Raw elapsed times and iteration counts are retained in collection order, with zero sample exclusions. The p95 is the nearest-rank percentile and standard deviation uses the sample denominator N−1. Speedup divides the baseline median by the contender median. Above 1× favors the contender.

Local reference run started at `2026-12-03T21:41:17.625254+00:00`. The [raw results](results.json) include every timed sample.

## Verdict — IT DEPENDS

Each parallel run used 2 workers. Rust reused pool wins at 10,000,000 (1.90×), loses at 100,000 (0.83×) and 1,000,000 (0.86×). Rust fresh pool wins at 1,000,000 (1.01×) and 10,000,000 (1.94×), loses at 100,000 (0.45×). Python reused pool wins at 100,000 (3.59×) and 1,000,000 (1.54×) and 10,000,000 (1.86×). Python fresh pool wins at 10,000,000 (1.20×), loses at 100,000 (0.06×) and 1,000,000 (0.27×).

**Conditions.** Shared Linux VM (AMD EPYC 9V74 80-Core Processor, 3 available logical CPUs, 2 CPU quota, Linux-6.18.64-x86_64-with-glibc2.41) · rustc 1.91.1 (ed61e7d7e 2025-11-07) · CPython 3.12.14.

## Results

| Workload | Sequential median (ms) | Sequential p95 (ms) | Sequential stddev (ms) | Parallel median (ms) | Parallel p95 (ms) | Parallel stddev (ms) | Speedup |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 100,000 · Rust · reused pool | 0.063 | 0.086 | 0.009 | 0.076 | 0.143 | 0.023 | 0.831× |
| 100,000 · Rust · fresh pool | 0.063 | 0.086 | 0.009 | 0.139 | 0.147 | 0.010 | 0.452× |
| 100,000 · Python · reused pool | 8.362 | 13.665 | 3.374 | 2.329 | 2.528 | 0.106 | 3.591× |
| 100,000 · Python · fresh pool | 8.362 | 13.665 | 3.374 | 143.927 | 196.457 | 19.591 | 0.058× |
| 1,000,000 · Rust · reused pool | 0.567 | 0.772 | 0.082 | 0.656 | 0.960 | 0.238 | 0.864× |
| 1,000,000 · Rust · fresh pool | 0.567 | 0.772 | 0.082 | 0.564 | 0.677 | 0.133 | 1.006× |
| 1,000,000 · Python · reused pool | 43.440 | 50.466 | 2.657 | 28.220 | 39.058 | 5.972 | 1.539× |
| 1,000,000 · Python · fresh pool | 43.440 | 50.466 | 2.657 | 160.028 | 200.419 | 15.665 | 0.271× |
| 10,000,000 · Rust · reused pool | 5.907 | 6.339 | 0.276 | 3.116 | 5.592 | 1.043 | 1.896× |
| 10,000,000 · Rust · fresh pool | 5.907 | 6.339 | 0.276 | 3.046 | 6.284 | 1.155 | 1.939× |
| 10,000,000 · Python · reused pool | 521.501 | 561.658 | 36.743 | 279.687 | 371.764 | 34.994 | 1.865× |
| 10,000,000 · Python · fresh pool | 521.501 | 561.658 | 36.743 | 436.398 | 479.785 | 33.414 | 1.195× |

---

Made by PTS6845 — https://battingchart300.github.io
