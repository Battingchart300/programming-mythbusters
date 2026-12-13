# Linked list is faster for insertions

## Hypothesis

Linked list is faster for insertions.

## Method

Compare Rust Vec<u64> and LinkedList<u64>, and Python list and collections.deque, at 1,000, 100,000 and 1,000,000 items. Each insert or delete is at the front. Edits run in groups of up to 64 and are undone outside timing. Containers are prebuilt and the Rust Vec reserves 64 extra slots. Each container stores the value one, and traversal sums all items. Python containers hold references to the same integer object. Front edits in contiguous arrays shift elements. Rust LinkedList allocates nodes and follows pointers, while deque uses blocks. Contiguous iteration can make better use of cache lines. Cache misses are not measured here.

Rust Instant and Python perf_counter_ns measure wall time. One pilot invocation sets iterations for a target batch of 1 ms, then the harness warms each case for at least 15 ms total before sampling. GC is disabled for Python timing. Cases run in blocks. Ratios compare medians. Reference runs retain 30 timed samples per case after warm-up. Batch elapsed time is divided by its iteration count. Median is the middle of the normalized samples, p95 uses the nearest rank, and standard deviation uses the sample denominator N−1. The median confidence interval uses binomial order statistics at ≥95% nominal coverage assuming independent draws. Blocks and shared-host scheduling can make timing samples dependent. Every timed sample contributes.

Reference run started at `2026-12-04T09:29:34.748578+00:00`. The [raw results](results.json) contain every timed sample.

## Results

Speedup is the first variant median divided by the displayed variant median for each workload.

| Workload | Variant | Median | p95 | Stddev | 95% median CI | Speedup | Bytes |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Rust · 1,000 · insert | Vec | 104.242 ns | 183.729 ns | 27.309 ns | 99.119 ns – 118.681 ns | 1.000× | — |
| Rust · 1,000 · insert | LinkedList | 9.364 ns | 13.328 ns | 1.967 ns | 8.340 ns – 9.866 ns | 11.132× | — |
| Rust · 1,000 · delete | Vec | 80.538 ns | 281.238 ns | 83.570 ns | 79.752 ns – 83.094 ns | 1.000× | — |
| Rust · 1,000 · delete | LinkedList | 12.562 ns | 38.817 ns | 10.743 ns | 8.276 ns – 19.754 ns | 6.411× | — |
| Rust · 1,000 · traverse | Vec | 76.778 ns | 78.000 ns | 2.245 ns | 76.778 ns – 77.889 ns | 1.000× | — |
| Rust · 1,000 · traverse | LinkedList | 1.237 µs | 2.259 µs | 2.211 µs | 1.236 µs – 1.242 µs | 0.062× | — |
| Rust · 100,000 · insert | Vec | 11.781 µs | 76.507 µs | 21.587 µs | 9.457 µs – 19.743 µs | 1.000× | — |
| Rust · 100,000 · insert | LinkedList | 6.430 ns | 20.693 ns | 4.876 ns | 6.409 ns – 7.478 ns | 1832.323× | — |
| Rust · 100,000 · delete | Vec | 9.348 µs | 19.203 µs | 3.108 µs | 9.308 µs – 9.876 µs | 1.000× | — |
| Rust · 100,000 · delete | LinkedList | 7.525 ns | 10.746 ns | 1.479 ns | 6.552 ns – 8.800 ns | 1242.262× | — |
| Rust · 100,000 · traverse | Vec | 10.235 µs | 11.972 µs | 1.060 µs | 9.381 µs – 10.888 µs | 1.000× | — |
| Rust · 100,000 · traverse | LinkedList | 154.115 µs | 166.497 µs | 6.640 µs | 151.511 µs – 157.185 µs | 0.066× | — |
| Rust · 1,000,000 · insert | Vec | 130.872 µs | 184.849 µs | 56.516 µs | 129.496 µs – 133.141 µs | 1.000× | — |
| Rust · 1,000,000 · insert | LinkedList | 6.388 ns | 32.100 ns | 8.695 ns | 6.366 ns – 6.418 ns | 20488.195× | — |
| Rust · 1,000,000 · delete | Vec | 105.785 µs | 321.601 µs | 79.611 µs | 97.617 µs – 124.538 µs | 1.000× | — |
| Rust · 1,000,000 · delete | LinkedList | 6.299 ns | 27.616 ns | 5.576 ns | 6.285 ns – 6.334 ns | 16795.099× | — |
| Rust · 1,000,000 · traverse | Vec | 112.129 µs | 143.126 µs | 22.357 µs | 80.362 µs – 116.516 µs | 1.000× | — |
| Rust · 1,000,000 · traverse | LinkedList | 1.743 ms | 2.042 ms | 120.080 µs | 1.720 ms – 1.766 ms | 0.064× | — |
| Python · 1,000 · insert | list | 273.162 ns | 380.432 ns | 48.721 ns | 265.850 ns – 306.798 ns | 1.000× | — |
| Python · 1,000 · insert | deque | 42.800 ns | 112.425 ns | 120.576 ns | 42.575 ns – 43.325 ns | 6.382× | — |
| Python · 1,000 · delete | list | 146.085 ns | 181.373 ns | 85.597 ns | 135.753 ns – 151.212 ns | 1.000× | — |
| Python · 1,000 · delete | deque | 16.272 ns | 22.694 ns | 2.897 ns | 15.971 ns – 20.820 ns | 8.977× | — |
| Python · 1,000 · traverse | list | 3.967 µs | 4.990 µs | 352.836 ns | 3.911 µs – 4.081 µs | 1.000× | — |
| Python · 1,000 · traverse | deque | 4.589 µs | 7.948 µs | 1.222 µs | 3.634 µs – 4.713 µs | 0.865× | — |
| Python · 100,000 · insert | list | 22.187 µs | 25.393 µs | 1.291 µs | 21.893 µs – 22.601 µs | 1.000× | — |
| Python · 100,000 · insert | deque | 38.476 ns | 39.846 ns | 3.979 ns | 38.380 ns – 38.557 ns | 576.658× | — |
| Python · 100,000 · delete | list | 12.379 µs | 19.527 µs | 3.913 µs | 11.081 µs – 14.275 µs | 1.000× | — |
| Python · 100,000 · delete | deque | 16.058 ns | 21.494 ns | 3.072 ns | 15.997 ns – 16.102 ns | 770.849× | — |
| Python · 100,000 · traverse | list | 342.497 µs | 504.612 µs | 60.249 µs | 339.085 µs – 346.303 µs | 1.000× | — |
| Python · 100,000 · traverse | deque | 362.087 µs | 392.908 µs | 24.157 µs | 360.164 µs – 368.481 µs | 0.946× | — |
| Python · 1,000,000 · insert | list | 181.960 µs | 228.304 µs | 23.935 µs | 180.743 µs – 187.629 µs | 1.000× | — |
| Python · 1,000,000 · insert | deque | 38.844 ns | 54.332 ns | 6.243 ns | 38.725 ns – 39.043 ns | 4684.380× | — |
| Python · 1,000,000 · delete | list | 100.136 µs | 237.742 µs | 52.660 µs | 98.528 µs – 107.081 µs | 1.000× | — |
| Python · 1,000,000 · delete | deque | 16.497 ns | 30.283 ns | 13.570 ns | 16.379 ns – 17.228 ns | 6070.131× | — |
| Python · 1,000,000 · traverse | list | 4.577 ms | 5.198 ms | 822.616 µs | 3.698 ms – 4.807 ms | 1.000× | — |
| Python · 1,000,000 · traverse | deque | 3.968 ms | 4.351 ms | 210.909 µs | 3.879 ms – 4.077 ms | 1.153× | — |

## Verdict — CONFIRMED

Rust · 1,000 · insert: LinkedList 11.13×. Rust · 1,000 · delete: LinkedList 6.41×. Rust · 1,000 · traverse: Vec 16.11×. Rust · 100,000 · insert: LinkedList 1832.32×. Rust · 100,000 · delete: LinkedList 1242.26×. Rust · 100,000 · traverse: Vec 15.06×. Rust · 1,000,000 · insert: LinkedList 20488.19×. Rust · 1,000,000 · delete: LinkedList 16795.10×. Rust · 1,000,000 · traverse: Vec 15.55×. Python · 1,000 · insert: deque 6.38×. Python · 1,000 · delete: deque 8.98×. Python · 1,000 · traverse: list 1.16×. Python · 100,000 · insert: deque 576.66×. Python · 100,000 · delete: deque 770.85×. Python · 100,000 · traverse: list 1.06×. Python · 1,000,000 · insert: deque 4684.38×. Python · 1,000,000 · delete: deque 6070.13×. Python · 1,000,000 · traverse: deque 1.15×.

**Conditions.** Shared Linux VM (AMD EPYC 9V74 80-Core Processor, 3 available logical CPUs, 2 CPU quota, Linux-6.18.64-x86_64-with-glibc2.41) · rustc 1.91.1 (ed61e7d7e 2025-11-07) · CPython 3.12.14.

---

Made by PTS6845 — https://battingchart300.github.io
