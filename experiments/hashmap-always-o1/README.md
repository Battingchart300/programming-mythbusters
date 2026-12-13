# A hash map is always O(1)

## Hypothesis

A hash map is always O(1).

## Method

Measure repeated membership checks for the first key, last key and an absent key at 10, 100, 10,000 and 100,000 entries. Lookup structures are prebuilt. Ordinary keys have distinct input hashes. The collision-heavy datasets force up to 256 distinct keys per hash, with the absent key colliding in the last group. Rust hashes a group field through the default randomly seeded HashMap hasher, and Python uses integer keys spaced by its hash modulus. The linear scan sees the same keys as the map within each regime. Expected O(1) assumes good hash distribution and controlled load. Identical hashes can require probing and comparing multiple keys. Bounded groups illustrate collisions, without estimating a worst-case asymptotic exponent.

Rust Instant and Python perf_counter_ns measure wall time. One pilot invocation sets iterations for a target batch of 1 ms, then the harness warms each case for at least 15 ms total before sampling. GC is disabled for Python timing. Cases run in blocks. Ratios compare medians. Reference runs retain 30 timed samples per case after warm-up. Batch elapsed time is divided by its iteration count. Median is the middle of the normalized samples, p95 uses the nearest rank, and standard deviation uses the sample denominator N−1. The median confidence interval uses binomial order statistics at ≥95% nominal coverage assuming independent draws. Blocks and shared-host scheduling can make timing samples dependent. Every timed sample contributes.

Reference run started at `2026-12-04T09:29:39.582421+00:00`. The [raw results](results.json) contain every timed sample.

## Results

Speedup is the first variant median divided by the displayed variant median for each workload.

| Workload | Variant | Median | p95 | Stddev | 95% median CI | Speedup | Bytes |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Rust · 10 · ordinary first | Linear scan | 1.632 ns | 1.634 ns | 0.501 ns | 1.595 ns – 1.632 ns | 1.000× | — |
| Rust · 10 · ordinary first | Hash map | 9.476 ns | 10.938 ns | 0.494 ns | 9.475 ns – 9.476 ns | 0.172× | — |
| Rust · 10 · ordinary last | Linear scan | 5.686 ns | 6.555 ns | 0.265 ns | 5.685 ns – 5.686 ns | 1.000× | — |
| Rust · 10 · ordinary last | Hash map | 9.475 ns | 10.195 ns | 0.272 ns | 9.475 ns – 9.856 ns | 0.600× | — |
| Rust · 10 · ordinary missing | Linear scan | 5.956 ns | 7.922 ns | 0.749 ns | 5.956 ns – 5.957 ns | 1.000× | — |
| Rust · 10 · ordinary missing | Hash map | 8.480 ns | 9.500 ns | 0.383 ns | 8.475 ns – 8.541 ns | 0.702× | — |
| Rust · 10 · collisions first | Linear scan | 1.605 ns | 2.065 ns | 0.257 ns | 1.595 ns – 1.606 ns | 1.000× | — |
| Rust · 10 · collisions first | Hash map | 9.476 ns | 10.244 ns | 0.299 ns | 9.475 ns – 9.476 ns | 0.169× | — |
| Rust · 10 · collisions last | Linear scan | 5.685 ns | 7.479 ns | 0.596 ns | 5.685 ns – 5.685 ns | 1.000× | — |
| Rust · 10 · collisions last | Hash map | 19.943 ns | 23.466 ns | 1.554 ns | 19.899 ns – 20.216 ns | 0.285× | — |
| Rust · 10 · collisions missing | Linear scan | 5.956 ns | 6.839 ns | 0.480 ns | 5.956 ns – 5.956 ns | 1.000× | — |
| Rust · 10 · collisions missing | Hash map | 19.898 ns | 21.381 ns | 0.638 ns | 19.897 ns – 19.898 ns | 0.299× | — |
| Rust · 100 · ordinary first | Linear scan | 1.616 ns | 1.620 ns | 0.088 ns | 1.616 ns – 1.616 ns | 1.000× | — |
| Rust · 100 · ordinary first | Hash map | 9.476 ns | 10.651 ns | 0.456 ns | 9.475 ns – 9.476 ns | 0.171× | — |
| Rust · 100 · ordinary last | Linear scan | 56.158 ns | 62.881 ns | 4.385 ns | 54.951 ns – 56.462 ns | 1.000× | — |
| Rust · 100 · ordinary last | Hash map | 9.483 ns | 14.187 ns | 1.664 ns | 9.476 ns – 10.018 ns | 5.922× | — |
| Rust · 100 · ordinary missing | Linear scan | 55.950 ns | 56.629 ns | 0.771 ns | 54.681 ns – 56.068 ns | 1.000× | — |
| Rust · 100 · ordinary missing | Hash map | 8.801 ns | 10.404 ns | 0.516 ns | 8.752 ns – 8.801 ns | 6.358× | — |
| Rust · 100 · collisions first | Linear scan | 1.616 ns | 1.942 ns | 0.104 ns | 1.606 ns – 1.619 ns | 1.000× | — |
| Rust · 100 · collisions first | Hash map | 9.479 ns | 11.701 ns | 0.710 ns | 9.478 ns – 9.480 ns | 0.170× | — |
| Rust · 100 · collisions last | Linear scan | 56.522 ns | 63.501 ns | 3.179 ns | 56.215 ns – 58.368 ns | 1.000× | — |
| Rust · 100 · collisions last | Hash map | 99.645 ns | 110.673 ns | 3.655 ns | 99.624 ns – 101.336 ns | 0.567× | — |
| Rust · 100 · collisions missing | Linear scan | 57.465 ns | 108.163 ns | 26.574 ns | 56.081 ns – 60.490 ns | 1.000× | — |
| Rust · 100 · collisions missing | Hash map | 136.318 ns | 394.133 ns | 103.665 ns | 104.088 ns – 197.967 ns | 0.422× | — |
| Rust · 10,000 · ordinary first | Linear scan | 1.611 ns | 1.615 ns | 0.101 ns | 1.609 ns – 1.611 ns | 1.000× | — |
| Rust · 10,000 · ordinary first | Hash map | 9.501 ns | 15.844 ns | 9.482 ns | 9.493 ns – 9.501 ns | 0.170× | — |
| Rust · 10,000 · ordinary last | Linear scan | 6.945 µs | 7.871 µs | 1.117 µs | 5.511 µs – 7.574 µs | 1.000× | — |
| Rust · 10,000 · ordinary last | Hash map | 9.500 ns | 10.033 ns | 4.742 ns | 9.500 ns – 9.509 ns | 731.002× | — |
| Rust · 10,000 · ordinary missing | Linear scan | 8.328 µs | 11.501 µs | 2.194 µs | 7.656 µs – 9.231 µs | 1.000× | — |
| Rust · 10,000 · ordinary missing | Hash map | 8.792 ns | 8.894 ns | 1.506 ns | 8.791 ns – 8.797 ns | 947.286× | — |
| Rust · 10,000 · collisions first | Linear scan | 1.594 ns | 1.596 ns | 0.001 ns | 1.593 ns – 1.595 ns | 1.000× | — |
| Rust · 10,000 · collisions first | Hash map | 9.503 ns | 9.513 ns | 1.829 ns | 9.494 ns – 9.503 ns | 0.168× | — |
| Rust · 10,000 · collisions last | Linear scan | 5.497 µs | 5.661 µs | 56.379 ns | 5.491 µs – 5.512 µs | 1.000× | — |
| Rust · 10,000 · collisions last | Hash map | 28.274 ns | 28.283 ns | 1.966 ns | 28.264 ns – 28.283 ns | 194.413× | — |
| Rust · 10,000 · collisions missing | Linear scan | 5.659 µs | 6.628 µs | 412.790 ns | 5.580 µs – 5.758 µs | 1.000× | — |
| Rust · 10,000 · collisions missing | Hash map | 28.724 ns | 42.730 ns | 8.744 ns | 28.722 ns – 28.735 ns | 197.032× | — |
| Rust · 100,000 · ordinary first | Linear scan | 1.607 ns | 1.635 ns | 0.316 ns | 1.606 ns – 1.633 ns | 1.000× | — |
| Rust · 100,000 · ordinary first | Hash map | 9.975 ns | 10.271 ns | 2.307 ns | 9.967 ns – 9.985 ns | 0.161× | — |
| Rust · 100,000 · ordinary last | Linear scan | 55.666 µs | 59.848 µs | 1.395 µs | 55.342 µs – 56.065 µs | 1.000× | — |
| Rust · 100,000 · ordinary last | Hash map | 10.663 ns | 93.872 ns | 25.505 ns | 10.662 ns – 10.677 ns | 5220.442× | — |
| Rust · 100,000 · ordinary missing | Linear scan | 66.934 µs | 103.655 µs | 20.970 µs | 58.718 µs – 73.869 µs | 1.000× | — |
| Rust · 100,000 · ordinary missing | Hash map | 12.481 ns | 12.495 ns | 0.010 ns | 12.481 ns – 12.494 ns | 5362.737× | — |
| Rust · 100,000 · collisions first | Linear scan | 1.624 ns | 1.628 ns | 0.003 ns | 1.624 ns – 1.626 ns | 1.000× | — |
| Rust · 100,000 · collisions first | Hash map | 9.863 ns | 9.875 ns | 0.009 ns | 9.863 ns – 9.875 ns | 0.165× | — |
| Rust · 100,000 · collisions last | Linear scan | 55.548 µs | 60.245 µs | 1.663 µs | 55.158 µs – 55.904 µs | 1.000× | — |
| Rust · 100,000 · collisions last | Hash map | 197.384 ns | 369.302 ns | 59.340 ns | 197.332 ns – 198.136 ns | 281.419× | — |
| Rust · 100,000 · collisions missing | Linear scan | 56.641 µs | 104.544 µs | 18.875 µs | 55.187 µs – 60.335 µs | 1.000× | — |
| Rust · 100,000 · collisions missing | Hash map | 200.693 ns | 782.352 ns | 186.834 ns | 200.637 ns – 214.570 ns | 282.228× | — |
| Python · 10 · ordinary first | Linear scan | 38.379 ns | 45.228 ns | 1.950 ns | 38.266 ns – 38.481 ns | 1.000× | — |
| Python · 10 · ordinary first | Hash map | 41.113 ns | 47.646 ns | 2.095 ns | 40.989 ns – 41.390 ns | 0.934× | — |
| Python · 10 · ordinary last | Linear scan | 79.614 ns | 86.571 ns | 2.670 ns | 78.886 ns – 80.603 ns | 1.000× | — |
| Python · 10 · ordinary last | Hash map | 39.647 ns | 41.022 ns | 2.761 ns | 39.606 ns – 39.750 ns | 2.008× | — |
| Python · 10 · ordinary missing | Linear scan | 82.830 ns | 88.364 ns | 2.273 ns | 82.670 ns – 84.220 ns | 1.000× | — |
| Python · 10 · ordinary missing | Hash map | 39.855 ns | 59.596 ns | 196.970 ns | 39.780 ns – 40.113 ns | 2.078× | — |
| Python · 10 · collisions first | Linear scan | 58.795 ns | 105.240 ns | 24.377 ns | 51.743 ns – 69.859 ns | 1.000× | — |
| Python · 10 · collisions first | Hash map | 40.146 ns | 42.032 ns | 4.207 ns | 39.988 ns – 40.313 ns | 1.465× | — |
| Python · 10 · collisions last | Linear scan | 91.943 ns | 105.723 ns | 4.462 ns | 91.655 ns – 92.603 ns | 1.000× | — |
| Python · 10 · collisions last | Hash map | 126.797 ns | 294.094 ns | 61.951 ns | 121.897 ns – 186.978 ns | 0.725× | — |
| Python · 10 · collisions missing | Linear scan | 99.050 ns | 181.320 ns | 25.920 ns | 93.632 ns – 114.176 ns | 1.000× | — |
| Python · 10 · collisions missing | Hash map | 128.457 ns | 405.167 ns | 83.657 ns | 128.043 ns – 128.718 ns | 0.771× | — |
| Python · 100 · ordinary first | Linear scan | 39.647 ns | 102.048 ns | 48.249 ns | 38.900 ns – 43.766 ns | 1.000× | — |
| Python · 100 · ordinary first | Hash map | 40.350 ns | 128.563 ns | 27.486 ns | 40.254 ns – 41.434 ns | 0.983× | — |
| Python · 100 · ordinary last | Linear scan | 497.701 ns | 606.713 ns | 44.920 ns | 483.020 ns – 523.080 ns | 1.000× | — |
| Python · 100 · ordinary last | Hash map | 40.175 ns | 89.536 ns | 59.962 ns | 40.070 ns – 41.437 ns | 12.388× | — |
| Python · 100 · ordinary missing | Linear scan | 481.199 ns | 746.812 ns | 81.167 ns | 466.000 ns – 502.055 ns | 1.000× | — |
| Python · 100 · ordinary missing | Hash map | 38.999 ns | 45.505 ns | 2.622 ns | 38.938 ns – 39.282 ns | 12.339× | — |
| Python · 100 · collisions first | Linear scan | 39.011 ns | 119.970 ns | 24.127 ns | 38.854 ns – 40.447 ns | 1.000× | — |
| Python · 100 · collisions first | Hash map | 40.293 ns | 51.317 ns | 4.156 ns | 40.194 ns – 40.768 ns | 0.968× | — |
| Python · 100 · collisions last | Linear scan | 663.757 ns | 2.341 µs | 534.531 ns | 646.963 ns – 734.588 ns | 1.000× | — |
| Python · 100 · collisions last | Hash map | 960.434 ns | 5.287 µs | 2.369 µs | 946.121 ns – 987.241 ns | 0.691× | — |
| Python · 100 · collisions missing | Linear scan | 643.370 ns | 680.251 ns | 14.756 ns | 630.341 ns – 645.734 ns | 1.000× | — |
| Python · 100 · collisions missing | Hash map | 969.231 ns | 1.592 µs | 451.557 ns | 935.732 ns – 1.007 µs | 0.664× | — |
| Python · 10,000 · ordinary first | Linear scan | 37.120 ns | 45.374 ns | 6.442 ns | 37.022 ns – 37.176 ns | 1.000× | — |
| Python · 10,000 · ordinary first | Hash map | 38.899 ns | 39.099 ns | 9.101 ns | 38.819 ns – 38.979 ns | 0.954× | — |
| Python · 10,000 · ordinary last | Linear scan | 63.049 µs | 73.372 µs | 4.316 µs | 61.148 µs – 66.067 µs | 1.000× | — |
| Python · 10,000 · ordinary last | Hash map | 39.685 ns | 40.273 ns | 3.077 ns | 39.579 ns – 39.805 ns | 1588.725× | — |
| Python · 10,000 · ordinary missing | Linear scan | 62.201 µs | 68.207 µs | 3.079 µs | 61.251 µs – 64.703 µs | 1.000× | — |
| Python · 10,000 · ordinary missing | Hash map | 38.294 ns | 115.053 ns | 24.585 ns | 38.208 ns – 38.380 ns | 1624.277× | — |
| Python · 10,000 · collisions first | Linear scan | 35.297 ns | 36.324 ns | 18.102 ns | 35.229 ns – 35.484 ns | 1.000× | — |
| Python · 10,000 · collisions first | Hash map | 39.885 ns | 50.130 ns | 2.724 ns | 39.798 ns – 39.979 ns | 0.885× | — |
| Python · 10,000 · collisions last | Linear scan | 62.360 µs | 85.940 µs | 7.396 µs | 61.967 µs – 64.910 µs | 1.000× | — |
| Python · 10,000 · collisions last | Hash map | 373.964 ns | 609.527 ns | 176.686 ns | 373.806 ns – 374.667 ns | 166.754× | — |
| Python · 10,000 · collisions missing | Linear scan | 62.415 µs | 81.095 µs | 8.670 µs | 61.852 µs – 65.724 µs | 1.000× | — |
| Python · 10,000 · collisions missing | Hash map | 408.000 ns | 423.000 ns | 4.957 ns | 405.750 ns – 408.250 ns | 152.978× | — |
| Python · 100,000 · ordinary first | Linear scan | 34.721 ns | 35.684 ns | 2.998 ns | 34.598 ns – 34.819 ns | 1.000× | — |
| Python · 100,000 · ordinary first | Hash map | 39.629 ns | 50.547 ns | 2.971 ns | 39.549 ns – 39.719 ns | 0.876× | — |
| Python · 100,000 · ordinary last | Linear scan | 615.334 µs | 747.829 µs | 46.302 µs | 613.616 µs – 629.560 µs | 1.000× | — |
| Python · 100,000 · ordinary last | Hash map | 37.504 ns | 37.943 ns | 0.315 ns | 37.276 ns – 37.634 ns | 16407.348× | — |
| Python · 100,000 · ordinary missing | Linear scan | 672.721 µs | 969.534 µs | 295.573 µs | 631.233 µs – 745.786 µs | 1.000× | — |
| Python · 100,000 · ordinary missing | Hash map | 37.469 ns | 105.478 ns | 24.239 ns | 37.324 ns – 37.612 ns | 17953.973× | — |
| Python · 100,000 · collisions first | Linear scan | 33.517 ns | 34.185 ns | 1.506 ns | 33.373 ns – 33.665 ns | 1.000× | — |
| Python · 100,000 · collisions first | Hash map | 38.979 ns | 55.764 ns | 6.432 ns | 38.895 ns – 39.401 ns | 0.860× | — |
| Python · 100,000 · collisions last | Linear scan | 639.822 µs | 760.399 µs | 53.711 µs | 620.827 µs – 687.799 µs | 1.000× | — |
| Python · 100,000 · collisions last | Hash map | 2.237 µs | 3.851 µs | 434.432 ns | 2.234 µs – 2.249 µs | 286.021× | — |
| Python · 100,000 · collisions missing | Linear scan | 644.288 µs | 852.828 µs | 89.612 µs | 620.286 µs – 697.503 µs | 1.000× | — |
| Python · 100,000 · collisions missing | Hash map | 2.250 µs | 3.443 µs | 555.711 ns | 2.249 µs – 2.254 µs | 286.389× | — |

## Verdict — BUSTED

Linear wins 25 of 48 cases in this lookup matrix. Linear wins in Rust · 10 · ordinary first (5.81×), Rust · 10 · ordinary last (1.67×), Rust · 10 · ordinary missing (1.42×), Rust · 10 · collisions first (5.90×), Rust · 10 · collisions last (3.51×), Rust · 10 · collisions missing (3.34×), Rust · 100 · ordinary first (5.86×), Rust · 100 · collisions first (5.87×), Rust · 100 · collisions last (1.76×), Rust · 100 · collisions missing (2.37×), Rust · 10,000 · ordinary first (5.90×), Rust · 10,000 · collisions first (5.96×), Rust · 100,000 · ordinary first (6.21×), Rust · 100,000 · collisions first (6.07×), Python · 10 · ordinary first (1.07×), Python · 10 · collisions last (1.38×), Python · 10 · collisions missing (1.30×), Python · 100 · ordinary first (1.02×), Python · 100 · collisions first (1.03×), Python · 100 · collisions last (1.45×), Python · 100 · collisions missing (1.51×), Python · 10,000 · ordinary first (1.05×), Python · 10,000 · collisions first (1.13×), Python · 100,000 · ordinary first (1.14×), Python · 100,000 · collisions first (1.16×). Rust missing lookup at 100,000 keys takes 16.08× ordinary time with collisions. Python missing lookup at 100,000 keys takes 60.04× ordinary time with collisions.

**Conditions.** Shared Linux VM (AMD EPYC 9V74 80-Core Processor, 3 available logical CPUs, 2 CPU quota, Linux-6.18.64-x86_64-with-glibc2.41) · rustc 1.91.1 (ed61e7d7e 2025-11-07) · CPython 3.12.14.

---

Made by PTS6845 — https://battingchart300.github.io
