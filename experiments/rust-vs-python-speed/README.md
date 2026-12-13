# Rust is always faster than Python

## Hypothesis

Rust is always faster than Python.

## Method

Both implementations sort 1,000,000 unsigned 32-bit values from the same LCG sequence (seed 0x6845, multiplier 1,664,525, increment 1,013,904,223, modulo 2³²) using their native stable sort. Timing includes copying and releasing the working array. Input generation is outside timing. Both implement the Sieve of Eratosthenes with explicit marking loops up to and including 1,000,000. Timing includes allocation, marking and a scan for the prime count and largest prime. This compares these implementations and standard representations (Rust Vec and Python list/bytearray).

Each case has 30 timed samples after warm-up. Criterion uses flat sampling with a 100 ms warm-up and a 100 ms target measurement window. Its sample time is divided by the recorded iteration count. pytest-benchmark uses three warm-up rounds and 30 one-iteration rounds with GC disabled during timing. Raw elapsed times and iteration counts are retained in collection order, with zero sample exclusions. The p95 is the nearest-rank percentile and standard deviation uses the sample denominator N−1. Speedup divides the baseline median by the contender median. Above 1× favors the contender.

Local reference run started at `2026-12-03T21:41:17.625254+00:00`. The [raw results](results.json) include every timed sample.

## Verdict — CONFIRMED

Rust wins the million-integer sort by 16.98× (357.60 ms less median latency per call). Rust wins the sieve through one million by 30.02× (73.04 ms less median latency per call). Neither task meets the practical threshold for Python (within 10% or 1 ms of Rust's median). Python is still close enough when the application can absorb the measured extra latency per call.

**Conditions.** Shared Linux VM (AMD EPYC 9V74 80-Core Processor, 3 available logical CPUs, 2 CPU quota, Linux-6.18.64-x86_64-with-glibc2.41) · rustc 1.91.1 (ed61e7d7e 2025-11-07) · CPython 3.12.14.

## Results

| Workload | Python median (ms) | Python p95 (ms) | Python stddev (ms) | Rust median (ms) | Rust p95 (ms) | Rust stddev (ms) | Speedup |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Sort 1,000,000 integers | 379.983 | 419.495 | 18.210 | 22.381 | 27.818 | 2.637 | 16.978× |
| Primes through 1,000,000 | 75.555 | 85.383 | 3.388 | 2.516 | 2.906 | 0.694 | 30.025× |

---

Made by PTS6845 — https://battingchart300.github.io
