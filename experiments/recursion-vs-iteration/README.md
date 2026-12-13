# Recursion is always slower

## Hypothesis

Recursion is always slower.

## Method

Fibonacci uses a linear two-value recurrence at n=10, 30 and 50. Factorial uses n=5, 12 and 20. Tree traversal sums a balanced implicit binary tree of 31, 255 or 1,023 nodes in depth-first order. The loop and Rust tail-recursive traversal use an explicit stack. Rust can optimize tail calls but does not guarantee it. Python uses its current interpreter recursion limit (recorded in results), does not eliminate tail calls, and all tested depths fit the default limit.

Rust Instant and Python perf_counter_ns measure wall time. One pilot invocation sets iterations for a target batch of 1 ms, then the harness warms each case for at least 15 ms total before sampling. GC is disabled for Python timing. Cases run in blocks. Ratios compare medians. Reference runs retain 30 timed samples per case after warm-up. Batch elapsed time is divided by its iteration count. Median is the middle of the normalized samples, p95 uses the nearest rank, and standard deviation uses the sample denominator N−1. The median confidence interval uses binomial order statistics at ≥95% nominal coverage assuming independent draws. Blocks and shared-host scheduling can make timing samples dependent. Every timed sample contributes.

Reference run started at `2026-12-04T09:29:38.246383+00:00`. The [raw results](results.json) contain every timed sample.

## Results

Speedup is the first variant median divided by the displayed variant median for each workload.

| Workload | Variant | Median | p95 | Stddev | 95% median CI | Speedup | Bytes |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Rust · 10 · fibonacci | Loop | 1.716 ns | 2.526 ns | 0.248 ns | 1.716 ns – 1.716 ns | 1.000× | — |
| Rust · 10 · fibonacci | Recursion | 12.455 ns | 14.956 ns | 1.179 ns | 12.453 ns – 12.455 ns | 0.138× | — |
| Rust · 10 · fibonacci | Tail recursion | 1.716 ns | 1.716 ns | 0.100 ns | 1.716 ns – 1.716 ns | 1.000× | — |
| Rust · 30 · fibonacci | Loop | 3.954 ns | 3.956 ns | 0.298 ns | 3.954 ns – 3.954 ns | 1.000× | — |
| Rust · 30 · fibonacci | Recursion | 40.064 ns | 43.829 ns | 5.262 ns | 40.064 ns – 40.412 ns | 0.099× | — |
| Rust · 30 · fibonacci | Tail recursion | 4.061 ns | 4.068 ns | 0.725 ns | 4.061 ns – 4.065 ns | 0.974× | — |
| Rust · 50 · fibonacci | Loop | 5.687 ns | 5.721 ns | 0.584 ns | 5.687 ns – 5.687 ns | 1.000× | — |
| Rust · 50 · fibonacci | Recursion | 63.220 ns | 72.571 ns | 4.121 ns | 63.012 ns – 64.372 ns | 0.090× | — |
| Rust · 50 · fibonacci | Tail recursion | 5.600 ns | 9.769 ns | 2.421 ns | 5.599 ns – 5.657 ns | 1.016× | — |
| Rust · 5 · factorial | Loop | 1.954 ns | 1.957 ns | 0.257 ns | 1.954 ns – 1.954 ns | 1.000× | — |
| Rust · 5 · factorial | Recursion | 2.166 ns | 2.887 ns | 0.201 ns | 2.166 ns – 2.166 ns | 0.902× | — |
| Rust · 5 · factorial | Tail recursion | 1.896 ns | 2.774 ns | 0.627 ns | 1.896 ns – 1.899 ns | 1.031× | — |
| Rust · 12 · factorial | Loop | 4.603 ns | 5.377 ns | 0.233 ns | 4.603 ns – 4.603 ns | 1.000× | — |
| Rust · 12 · factorial | Recursion | 4.062 ns | 6.587 ns | 0.975 ns | 4.061 ns – 4.062 ns | 1.133× | — |
| Rust · 12 · factorial | Tail recursion | 4.062 ns | 5.343 ns | 1.677 ns | 4.061 ns – 4.062 ns | 1.133× | — |
| Rust · 20 · factorial | Loop | 6.904 ns | 7.976 ns | 0.397 ns | 6.904 ns – 6.904 ns | 1.000× | — |
| Rust · 20 · factorial | Recursion | 7.801 ns | 10.662 ns | 2.089 ns | 6.408 ns – 8.242 ns | 0.885× | — |
| Rust · 20 · factorial | Tail recursion | 7.239 ns | 38.271 ns | 24.232 ns | 6.408 ns – 11.604 ns | 0.954× | — |
| Rust · 31 · tree | Loop | 108.180 ns | 148.614 ns | 15.211 ns | 105.387 ns – 111.189 ns | 1.000× | — |
| Rust · 31 · tree | Recursion | 104.850 ns | 158.511 ns | 20.441 ns | 101.512 ns – 107.049 ns | 1.032× | — |
| Rust · 31 · tree | Tail recursion | 199.421 ns | 273.300 ns | 41.343 ns | 198.869 ns – 203.852 ns | 0.542× | — |
| Rust · 255 · tree | Loop | 387.111 ns | 475.836 ns | 44.258 ns | 379.056 ns – 413.219 ns | 1.000× | — |
| Rust · 255 · tree | Recursion | 898.064 ns | 1.201 µs | 1.029 µs | 836.640 ns – 911.955 ns | 0.431× | — |
| Rust · 255 · tree | Tail recursion | 1.073 µs | 1.560 µs | 160.009 ns | 1.069 µs – 1.137 µs | 0.361× | — |
| Rust · 1,023 · tree | Loop | 1.563 µs | 3.919 µs | 778.934 ns | 1.434 µs – 1.845 µs | 1.000× | — |
| Rust · 1,023 · tree | Recursion | 3.395 µs | 4.368 µs | 322.814 ns | 3.356 µs – 3.457 µs | 0.460× | — |
| Rust · 1,023 · tree | Tail recursion | 7.462 µs | 8.744 µs | 655.685 ns | 7.290 µs – 7.583 µs | 0.209× | — |
| Python · 10 · fibonacci | Loop | 319.487 ns | 567.242 ns | 93.228 ns | 305.422 ns – 334.677 ns | 1.000× | — |
| Python · 10 · fibonacci | Recursion | 725.070 ns | 1.538 µs | 327.612 ns | 578.528 ns – 947.109 ns | 0.441× | — |
| Python · 30 · fibonacci | Loop | 543.799 ns | 1.339 µs | 242.106 ns | 539.310 ns – 564.764 ns | 1.000× | — |
| Python · 30 · fibonacci | Recursion | 1.679 µs | 2.092 µs | 124.278 ns | 1.666 µs – 1.691 µs | 0.324× | — |
| Python · 50 · fibonacci | Loop | 922.285 ns | 991.986 ns | 28.836 ns | 917.326 ns – 941.282 ns | 1.000× | — |
| Python · 50 · fibonacci | Recursion | 2.814 µs | 5.402 µs | 941.512 ns | 2.788 µs – 2.965 µs | 0.328× | — |
| Python · 5 · factorial | Loop | 152.585 ns | 205.997 ns | 15.611 ns | 152.253 ns – 153.301 ns | 1.000× | — |
| Python · 5 · factorial | Recursion | 211.750 ns | 337.533 ns | 60.721 ns | 210.714 ns – 231.047 ns | 0.721× | — |
| Python · 12 · factorial | Loop | 286.800 ns | 336.126 ns | 30.655 ns | 265.189 ns – 303.426 ns | 1.000× | — |
| Python · 12 · factorial | Recursion | 514.753 ns | 684.446 ns | 553.806 ns | 480.433 ns – 547.721 ns | 0.557× | — |
| Python · 20 · factorial | Loop | 521.025 ns | 761.843 ns | 144.586 ns | 500.389 ns – 548.924 ns | 1.000× | — |
| Python · 20 · factorial | Recursion | 916.248 ns | 1.315 µs | 194.394 ns | 852.424 ns – 981.329 ns | 0.569× | — |
| Python · 31 · tree | Loop | 3.323 µs | 5.348 µs | 633.150 ns | 3.118 µs – 3.482 µs | 1.000× | — |
| Python · 31 · tree | Recursion | 3.502 µs | 5.611 µs | 1.423 µs | 3.336 µs – 4.207 µs | 0.949× | — |
| Python · 255 · tree | Loop | 31.753 µs | 54.131 µs | 8.193 µs | 29.800 µs – 33.923 µs | 1.000× | — |
| Python · 255 · tree | Recursion | 33.759 µs | 65.703 µs | 16.618 µs | 32.376 µs – 36.080 µs | 0.941× | — |
| Python · 1,023 · tree | Loop | 146.197 µs | 186.367 µs | 14.216 µs | 143.213 µs – 151.236 µs | 1.000× | — |
| Python · 1,023 · tree | Recursion | 176.438 µs | 224.894 µs | 23.648 µs | 167.817 µs – 189.140 µs | 0.829× | — |

## Verdict — IT DEPENDS

Rust · 10 · fibonacci · Recursion / loop: 7.26×. Rust · 10 · fibonacci · Tail recursion / loop: 1.00×. Rust · 30 · fibonacci · Recursion / loop: 10.13×. Rust · 30 · fibonacci · Tail recursion / loop: 1.03×. Rust · 50 · fibonacci · Recursion / loop: 11.12×. Rust · 50 · fibonacci · Tail recursion / loop: 0.98×. Rust · 5 · factorial · Recursion / loop: 1.11×. Rust · 5 · factorial · Tail recursion / loop: 0.97×. Rust · 12 · factorial · Recursion / loop: 0.88×. Rust · 12 · factorial · Tail recursion / loop: 0.88×. Rust · 20 · factorial · Recursion / loop: 1.13×. Rust · 20 · factorial · Tail recursion / loop: 1.05×. Rust · 31 · tree · Recursion / loop: 0.97×. Rust · 31 · tree · Tail recursion / loop: 1.84×. Rust · 255 · tree · Recursion / loop: 2.32×. Rust · 255 · tree · Tail recursion / loop: 2.77×. Rust · 1,023 · tree · Recursion / loop: 2.17×. Rust · 1,023 · tree · Tail recursion / loop: 4.77×. Python · 10 · fibonacci · Recursion / loop: 2.27×. Python · 30 · fibonacci · Recursion / loop: 3.09×. Python · 50 · fibonacci · Recursion / loop: 3.05×. Python · 5 · factorial · Recursion / loop: 1.39×. Python · 12 · factorial · Recursion / loop: 1.79×. Python · 20 · factorial · Recursion / loop: 1.76×. Python · 31 · tree · Recursion / loop: 1.05×. Python · 255 · tree · Recursion / loop: 1.06×. Python · 1,023 · tree · Recursion / loop: 1.21×.

**Conditions.** Shared Linux VM (AMD EPYC 9V74 80-Core Processor, 3 available logical CPUs, 2 CPU quota, Linux-6.18.64-x86_64-with-glibc2.41) · rustc 1.91.1 (ed61e7d7e 2025-11-07) · CPython 3.12.14.

---

Made by PTS6845 — https://battingchart300.github.io
