"""Experiment definitions, raw sample validation, and report calculations."""

from dataclasses import dataclass
from itertools import product
import math
from pathlib import Path
import statistics

ROOT = Path(__file__).resolve().parent
CREDIT = "Made by PTS6845 — https://battingchart300.github.io"
LANGUAGE, SEARCH, PARALLEL = (
    "rust-vs-python-speed", "binary-vs-linear-search", "parallel-always-faster"
)
SEARCH_SIZES = tuple(range(1, 33)) + (
    48, 64, 80, 100, 160, 256, 512, 1024, 4096, 10_000, 65_536, 262_144, 1_000_000
)
MAIN_SEARCH_SIZES = (100, 10_000, 1_000_000)
SEARCH_CASES = ("start", "middle", "end", "missing")
PARALLEL_SIZES = (100_000, 1_000_000, 10_000_000)


@dataclass(frozen=True)
class Experiment:
    title: str
    method: str
    unit: str
    scale: int
    baseline: str
    contender: str


EXPERIMENTS = {
    LANGUAGE: Experiment(
        "Rust is always faster than Python",
        "Both implementations sort 1,000,000 unsigned 32-bit values from the same "
        "LCG sequence (seed 0x6845, multiplier 1,664,525, increment 1,013,904,223, "
        "modulo 2³²) using their native stable sort. Timing includes copying and "
        "releasing the working array. Input generation is outside timing. Both "
        "implement the Sieve of Eratosthenes with explicit marking loops up to "
        "and including 1,000,000. Timing includes allocation, marking and a scan "
        "for the prime count and largest prime. This compares these implementations "
        "and standard representations (Rust Vec and Python list/bytearray).",
        "ms", 1_000_000, "Python", "Rust",
    ),
    SEARCH: Experiment(
        "Binary search is always better than linear search",
        "Both Rust implementations search the same sorted, unique u32 array "
        "[0, 2, …, 2(N−1)] for index 0, index ⌊N/2⌋, index N−1, or the "
        "absent odd key N OR 1 near the middle. Array construction is outside "
        "timing. The same key and array are reused across a measurement. "
        "Linear search stops at the first match. Binary search stops at an "
        "exact midpoint match or when its interval is empty. The pair order "
        "alternates by size and case. Small sizes 1–32 and a wider grid locate "
        "crossovers. Cache residency, data layout and repeated-key prediction "
        "can affect the results.",
        "ns", 1, "Linear", "Binary",
    ),
    PARALLEL: Experiment(
        "Parallelization always makes a program faster",
        "Sum i² for every integer i in [0, N) with exact arithmetic (Rust "
        "u128, Python int), at 100,000, 1,000,000 and 10,000,000 elements. "
        "Rust black-boxes each input value to prevent a closed-form compiler "
        "substitution. Both parallel implementations split the range into "
        "equal contiguous chunks, one per worker, and reduce the partial sums. "
        "Python multiprocessing uses spawn on both platforms. Reused pools "
        "include dispatch, work and reduction. Fresh pools also include worker "
        "startup and shutdown on each invocation. Chunk bounds are "
        "precomputed. Method order rotates by size. Because each method runs in "
        "a separate block, check the timing spread before generalizing a "
        "wall-clock speedup, especially when it exceeds the worker count.",
        "ms", 1_000_000, "Sequential", "Parallel",
    ),
}


def comparisons(slug):
    """Yield the displayed workload and the two exact benchmark identifiers."""
    if slug == LANGUAGE:
        for task, label in [
            ("sort", "Sort 1,000,000 integers"),
            ("primes", "Primes through 1,000,000"),
        ]:
            yield label, f"language/{task}/python", f"language/{task}/rust"
    elif slug == SEARCH:
        for size, case in product(SEARCH_SIZES, SEARCH_CASES):
            base = f"search/{size}/{case}"
            yield f"{size:,} · {case}", f"{base}/linear", f"{base}/binary"
    elif slug == PARALLEL:
        for size, language, mode in product(
            PARALLEL_SIZES, ("rust", "python"), ("parallel", "cold")
        ):
            base = f"parallel/{size}/{language}"
            label = f"{size:,} · {language.title()} · "
            label += "reused pool" if mode == "parallel" else "fresh pool"
            yield label, f"{base}/sequential", f"{base}/{mode}"
    else:
        raise ValueError(f"Unknown experiment: {slug}")


def summarize(raw):
    elapsed, iterations = raw["elapsed"], raw["iterations"]
    if len(elapsed) != len(iterations) or len(elapsed) < 30:
        raise ValueError("Each benchmark must provide at least 30 complete samples")
    scale = {"ns": 1, "s": 1_000_000_000}[raw["unit"]]
    if any(not isinstance(n, int) or n < 1 for n in iterations):
        raise ValueError("Sample iteration counts must be positive integers")
    samples = [duration * scale / count for duration, count in zip(elapsed, iterations)]
    if not all(math.isfinite(sample) and sample > 0 for sample in samples):
        raise ValueError("Sample durations must be finite and positive")
    return {
        "n": len(samples),
        "median_ns": statistics.median(samples),
        "p95_ns": sorted(samples)[math.ceil(0.95 * len(samples)) - 1],
        "stddev_ns": statistics.stdev(samples),
    }


def validate(slug, results):
    expected = {key for _, baseline, contender in comparisons(slug) for key in (baseline, contender)}
    actual = set(results["measurements"])
    if results["schema_version"] != 1 or results["slug"] != slug or expected != actual:
        raise ValueError(f"{slug} has an unexpected schema or benchmark set")
    for key, measurement in results["measurements"].items():
        if summarize(measurement["raw"]) != measurement["summary"]:
            raise ValueError(f"{key} summary does not match the raw samples")


def rows(results):
    measurements = results["measurements"]
    for label, baseline_id, contender_id in comparisons(results["slug"]):
        baseline = measurements[baseline_id]["summary"]
        contender = measurements[contender_id]["summary"]
        yield label, baseline_id, baseline, contender, baseline["median_ns"] / contender["median_ns"]


def conditions(results):
    machine = results["machine"]
    budget = machine.get("cpu_quota")
    quota = f", {budget:g} CPU quota" if budget is not None else ""
    return (
        f"{machine['class']} ({machine['cpu']}, {machine['logical_cpus']} available logical CPUs"
        f"{quota}, {machine['os']}) · {machine['rust']} · {machine['python']}"
    )


def crossover(results):
    """Report observed points and brackets on the measured grid for each key."""
    ratios = {
        (int(size), case): ratio
        for _, key, _, _, ratio in rows(results)
        for _, size, case, _ in [key.split("/")]
    }
    summary = []
    for case in SEARCH_CASES:
        winning = [size for size in SEARCH_SIZES if ratios[size, case] > 1]
        if not winning:
            summary.append((case, "None", "None"))
            continue
        first = winning[0]
        if winning[-1] != SEARCH_SIZES[-1]:
            summary.append((case, f"{first:,}", "None through largest size"))
            continue
        winning_set = set(winning)
        earlier = [size for size in SEARCH_SIZES if size not in winning_set]
        if earlier:
            last_loss = earlier[-1]
            sustained = SEARCH_SIZES[SEARCH_SIZES.index(last_loss) + 1]
            bracket = f">{last_loss:,} to ≤{sustained:,}"
        else:
            bracket = f"≤{SEARCH_SIZES[0]:,} (smallest tested size)"
        summary.append((case, f"{first:,}", bracket))
    return summary


def verdict(results):
    slug = results["slug"]
    data = list(rows(results))
    ratios = [row[-1] for row in data]
    if slug == LANGUAGE:
        details = []
        close = []
        for (label, _, python, rust, ratio), task in zip(
            data, ("million-integer sort", "sieve through one million"), strict=True
        ):
            extra_ms = (python["median_ns"] - rust["median_ns"]) / 1_000_000
            if ratio > 1:
                details.append(f"Rust wins the {task} by {ratio:.2f}×")
                if ratio <= 1.10 or extra_ms <= 1:
                    close.append(label.lower())
                details[-1] += f" ({extra_ms:.2f} ms less median latency per call)"
            elif ratio < 1:
                details.append(f"Python wins the {task} by {1 / ratio:.2f}×")
            else:
                details.append(f"The {task} has equal medians")
        description = ". ".join(details) + ". "
        if close:
            description += f"Python meets the practical threshold for {', '.join(close)}."
        elif all(ratio > 1 for ratio in ratios):
            description += (
                "Neither task meets the practical threshold for Python "
                "(within 10% or 1 ms of Rust's median). Python is still close "
                "enough when the application can absorb the measured extra "
                "latency per call."
            )
        else:
            description += (
                "The practical threshold is within 10% or 1 ms of Rust's median. "
                "Where Python is faster, Rust offers no median latency advantage."
            )
    elif slug == SEARCH:
        wins = sum(ratio > 1 for ratio in ratios)
        losses = sum(ratio < 1 for ratio in ratios)
        description = (
            f"On fixed-key searches of sorted u32 arrays from 1 to 1,000,000 "
            f"elements, binary wins {wins} cases, linear wins {losses}, and "
            f"{len(data) - wins - losses} tie by median. The crossover table "
            "gives the first tested binary win and whether it persists for "
            "each key position."
        )
    else:
        fragments = []
        for language, mode in product(("rust", "python"), ("parallel", "cold")):
            label = f"{language.title()} {'reused' if mode == 'parallel' else 'fresh'} pool"
            by_outcome = {"wins": [], "loses": [], "ties": []}
            for size in PARALLEL_SIZES:
                key = f"parallel/{size}/{language}/{mode}"
                measurement = results["measurements"]
                base = measurement[f"parallel/{size}/{language}/sequential"]["summary"]["median_ns"]
                ratio = base / measurement[key]["summary"]["median_ns"]
                outcome = "wins" if ratio > 1 else "loses" if ratio < 1 else "ties"
                by_outcome[outcome].append(f"{size:,} ({ratio:.2f}×)")
            observations = ", ".join(
                f"{outcome} at {' and '.join(points)}"
                for outcome, points in by_outcome.items() if points
            )
            fragments.append(f"{label} {observations}.")
        description = f"Each parallel run used {results['workers']} workers. "
        description += " ".join(fragments)
    if all(ratio > 1 for ratio in ratios):
        status = "CONFIRMED"
    elif any(ratio > 1 for ratio in ratios):
        status = "IT DEPENDS"
    else:
        status = "BUSTED"
    return {"status": status, "description": description, "conditions": conditions(results)}


def median_interval(samples):
    """Distribution-free two-sided order-statistic interval for the median."""
    ordered = sorted(samples)
    n = len(ordered)
    lower = sum_tail = 0
    for rank in range(n // 2):
        sum_tail += math.comb(n, rank)
        if sum_tail * 40 > 2**n:
            break
        lower = rank
    return [ordered[lower], ordered[-1 - lower]]


def statistics_v2(raw, rounds):
    """Validate a measured batch series and add a median confidence interval."""
    if rounds not in (10, 30) or len(raw["elapsed"]) != rounds:
        raise ValueError(f"Expected {rounds} timed samples")
    scale = {"ns": 1, "s": 1_000_000_000}[raw["unit"]]
    iterations = raw["iterations"]
    if len(iterations) != rounds or any(type(n) is not int or n < 1 for n in iterations):
        raise ValueError("Invalid sample iteration counts")
    samples = [duration * scale / count for duration, count in zip(raw["elapsed"], iterations)]
    if not all(math.isfinite(sample) and sample > 0 for sample in samples):
        raise ValueError("Sample durations must be finite and positive")
    return {
        "n": rounds,
        "median_ns": statistics.median(samples),
        "p95_ns": sorted(samples)[math.ceil(0.95 * rounds) - 1],
        "stddev_ns": statistics.stdev(samples),
        "median_ci95_ns": median_interval(samples),
    }


def scoped_verdict(results):
    if results["slug"] in EXPERIMENTS:
        return verdict(results)
    from lab_v2 import verdict_v2
    return verdict_v2(results, conditions(results))


def validate_v2(results):
    from lab_v2 import matrix
    slug = results["slug"]
    if results["schema_version"] == 1:
        validate(slug, results)
        return
    if results["schema_version"] != 2:
        raise ValueError(f"{slug} has an unexpected schema version")
    if slug in EXPERIMENTS:
        expected = {key for _, baseline, contender in comparisons(slug) for key in (baseline, contender)}
    else:
        expected = {
            f"{language}/{size}/{task}/{variant}"
            for language, size, task, variants in matrix(slug) for variant in variants
        }
    if expected != results["measurements"].keys():
        missing = expected - results["measurements"].keys()
        extra = results["measurements"].keys() - expected
        raise ValueError(f"{slug} has wrong benchmark cases. Missing {missing}. Extra {extra}.")
    rounds = results["rounds"]
    if (rounds == 10) != (results["role"] == "quick"):
        raise ValueError(f"{slug} has inconsistent run role and sample count")
    for key, measurement in results["measurements"].items():
        if statistics_v2(measurement["raw"], rounds) != measurement["summary"]:
            raise ValueError(f"{key} summary does not match the raw samples")
