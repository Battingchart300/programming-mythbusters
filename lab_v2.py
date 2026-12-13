"""Workload matrix and verdict rules for the v0.2 experiments."""

from dataclasses import dataclass
from itertools import product


@dataclass(frozen=True)
class Study:
    title: str
    method: str
    python: bool = True


STUDIES = {
    "linked-list-vs-array": Study(
        "Linked list is faster for insertions",
        "Compare Rust Vec<u64> and LinkedList<u64>, and Python list and collections.deque, "
        "at 1,000, 100,000 and 1,000,000 items. Each insert or delete is at the front. "
        "Edits run in groups of up to 64 and are undone outside timing. Containers are "
        "prebuilt and the Rust Vec reserves 64 extra slots. Each container stores "
        "the value one, and traversal sums all items. Python containers hold "
        "references to the same integer object. "
        "Front edits in contiguous arrays shift elements. Rust LinkedList allocates "
        "nodes and follows pointers, while deque uses blocks. Contiguous iteration "
        "can make better use of cache lines. Cache misses are not measured here.",
    ),
    "recursion-vs-iteration": Study(
        "Recursion is always slower",
        "Fibonacci uses a linear two-value recurrence at n=10, 30 and 50. Factorial uses "
        "n=5, 12 and 20. Tree traversal sums a balanced implicit binary tree of 31, 255 "
        "or 1,023 nodes in depth-first order. The loop and Rust tail-recursive traversal "
        "use an explicit stack. Rust can optimize tail calls but does not guarantee it. "
        "Python uses its current interpreter recursion limit (recorded in results), does "
        "not eliminate tail calls, and all tested depths fit the default limit.",
    ),
    "hashmap-always-o1": Study(
        "A hash map is always O(1)",
        "Measure repeated membership checks for the first key, last key and an absent "
        "key at 10, 100, 10,000 and 100,000 entries. Lookup structures are prebuilt. "
        "Ordinary keys have distinct input hashes. The collision-heavy datasets force up "
        "to 256 distinct keys per hash, with the absent key colliding in the last group. "
        "Rust hashes a group field through the default randomly seeded HashMap hasher, "
        "and Python uses integer keys spaced by its hash modulus. "
        "The linear scan sees the same keys as the map within each regime. Expected O(1) "
        "assumes good hash distribution and controlled load. Identical hashes can require "
        "probing and comparing multiple keys. Bounded groups illustrate collisions, "
        "without estimating a worst-case asymptotic exponent.",
    ),
    "compiler-opt-matters": Study(
        "Release optimisation changes nothing",
        "Call the unmodified v0.1 sort and sieve on their original million-element "
        "workloads. Rust uses explicit Cargo profiles with opt-level=0 (dev, debug "
        "assertions and overflow checks enabled) and opt-level=2 (release-derived). "
        "The comparison covers both profile optimization and check settings. CPython "
        "runs both functions under normal and -O interpreters as a secondary comparison. "
        "Python -O removes assertions and __debug__ branches, and neither is timed here. "
        "A median change of at least 10% is considered material for this verdict.",
    ),
    "string-concat": Study(
        "Joining strings with + is always slow",
        "Build 10,000, 100,000 and 1,000,000 bytes of ASCII from identical prebuilt "
        "20-byte fragments. Rust compares owned String + &str, join, push_str with "
        "default capacity, and push_str with preallocated final capacity. Python "
        "compares local-variable + and str.join. Both implementations can reuse the "
        "accumulator in some situations. All timed paths build the complete string.",
    ),
    "json-vs-binary": Study(
        "JSON is fine, binary formats are not worth it",
        "Encode and decode 10,000 deterministic (u32 identifier, signed i64 value, "
        "boolean) records. Rust uses compact serde_json objects and bincode 1.3.3 "
        "default serialization. Python uses compact UTF-8 JSON arrays and standard "
        "struct packing with little-endian <Iq? fixed-width records. Each format "
        "decodes to the same in-language record representation. Payload size counts "
        "encoded bytes. The language implementations use different schemas and the "
        "comparisons are within each language. The verdict treats a median time ratio "
        "of at least 1.10× in favor of binary or a payload reduction of at least 10% "
        "as a reason to consider binary.",
    ),
    "cache-aos-vs-soa": Study(
        "Data layout in memory does not matter",
        "Sum field zero over 1,000,000 Rust records, each with eight u64 fields. "
        "Array-of-structs visits one field at a 64-byte stride. Struct-of-arrays "
        "visits contiguous 8-byte values. Construction is outside timing. Both "
        "inputs carry the same values. Contiguous access uses more of each cache "
        "line and can enable vectorization. Cache counters are not measured.",
        False,
    ),
    "sort-algorithm-choice": Study(
        "The built-in sort is always the fastest",
        "Sort u32 arrays of 100, 10,000 and 1,000,000 values. Random input uses the "
        "v0.1 seed and sequence. Nearly sorted input swaps one adjacent pair every "
        "100 positions. Reverse input is strictly descending. Compare Rust's default "
        "stable sort, sort_unstable, and stable blocked insertion sort. Insertion "
        "binary-searches sorted blocks, shifts within a block and splits blocks above "
        "512 entries. This keeps the million-element trials practical. Each invocation "
        "restores a preallocated working array outside timing and validates output on "
        "the first warm-up. All allocation inside the sort itself is timed.",
        False,
    ),
}

SIZES = (1_000, 100_000, 1_000_000)
STRING_SIZES = (10_000, 100_000, 1_000_000)
LABELS = {
    "vec": "Vec", "linked": "LinkedList", "list": "list", "deque": "deque",
    "loop": "Loop", "recursive": "Recursion", "tail": "Tail recursion",
    "linear": "Linear scan", "map": "Hash map", "debug": "Rust −O0",
    "release": "Rust −O2", "normal": "Normal Python", "optimized": "Python −O",
    "plus": "+ loop", "join": "join", "push": "push_str", "reserved": "Reserved push_str",
    "json": "JSON", "binary": "Binary", "aos": "Array of structs", "soa": "Struct of arrays",
    "stable": "sort", "unstable": "sort_unstable", "insertion": "Blocked insertion",
}


def matrix(slug):
    """Yield (language, size, operation, variant names) in report order."""
    languages = ("rust", "python")
    if slug == "linked-list-vs-array":
        for language, size, operation in product(languages, SIZES, ("insert", "delete", "traverse")):
            yield language, size, operation, ("vec", "linked") if language == "rust" else ("list", "deque")
    elif slug == "recursion-vs-iteration":
        for language, (task, sizes) in product(languages, (
            ("fibonacci", (10, 30, 50)), ("factorial", (5, 12, 20)), ("tree", (31, 255, 1023))
        )):
            for size in sizes:
                yield language, size, task, ("loop", "recursive", "tail") if language == "rust" else ("loop", "recursive")
    elif slug == "hashmap-always-o1":
        cases = tuple(f"{regime}-{position}" for regime, position in product(
            ("ordinary", "collisions"), ("first", "last", "missing")
        ))
        for language, size, case in product(languages, (10, 100, 10_000, 100_000), cases):
            yield language, size, case, ("linear", "map")
    elif slug == "compiler-opt-matters":
        for language, task in product(languages, ("sort", "sieve")):
            yield language, 1_000_000, task, ("debug", "release") if language == "rust" else ("normal", "optimized")
    elif slug == "string-concat":
        for language, size in product(languages, STRING_SIZES):
            yield language, size, "concat", ("plus", "join", "push", "reserved") if language == "rust" else ("plus", "join")
    elif slug == "json-vs-binary":
        for language, direction in product(languages, ("encode", "decode")):
            yield language, 10_000, direction, ("json", "binary")
    elif slug == "cache-aos-vs-soa":
        yield "rust", 1_000_000, "sum", ("aos", "soa")
    elif slug == "sort-algorithm-choice":
        for size, pattern in product((100, 10_000, 1_000_000), ("random", "nearly-sorted", "reverse")):
            yield "rust", size, pattern, ("stable", "unstable", "insertion")
    else:
        raise ValueError(f"Unknown experiment: {slug}")


def case_label(language, size, task):
    return f"{'Rust' if language == 'rust' else 'Python'} · {size:,} · {task.replace('-', ' ')}"


def groups(results):
    for language, size, task, variants in matrix(results["slug"]):
        yield (language, size, task), {
            variant: results["measurements"][f"{language}/{size}/{task}/{variant}"]
            for variant in variants
        }


def median(item):
    return item["summary"]["median_ns"]


def classify(matches):
    return "CONFIRMED" if all(matches) else "IT DEPENDS" if any(matches) else "BUSTED"


def verdict_v2(results, conditions):
    slug = results["slug"]
    data = list(groups(results))
    notes = []
    matches = []
    if slug == "linked-list-vs-array":
        for (language, size, task), cases in data:
            base, contender = cases.values()
            ratio = median(base) / median(contender)
            if task == "insert":
                matches.append(ratio > 1)
            winner = min(cases, key=lambda variant: median(cases[variant]))
            lead = max(ratio, 1 / ratio)
            notes.append(f"{case_label(language, size, task)}: {LABELS[winner]} {lead:.2f}×")
    elif slug == "recursion-vs-iteration":
        for (language, size, task), cases in data:
            loop = median(cases["loop"])
            for variant, stats in cases.items():
                if variant == "loop":
                    continue
                ratio = median(stats) / loop
                matches.append(ratio > 1)
                notes.append(f"{case_label(language, size, task)} · {LABELS[variant]} / loop: {ratio:.2f}×")
    elif slug == "hashmap-always-o1":
        linear = []
        ratio_by_regime = {}
        for (language, size, task), cases in data:
            ratio = median(cases["linear"]) / median(cases["map"])
            if ratio < 1:
                linear.append((language, size, task, 1 / ratio))
            ratio_by_regime[(language, size, task)] = median(cases["map"])
        examples = ", ".join(
            f"{case_label(language, size, task)} ({factor:.2f}×)"
            for language, size, task, factor in linear
        )
        notes.append(f"Linear wins {len(linear)} of {len(data)} cases in this lookup matrix.")
        if examples:
            notes.append(f"Linear wins in {examples}.")
        for language in ("rust", "python"):
            ordinary = ratio_by_regime[language, 100_000, "ordinary-missing"]
            collision = ratio_by_regime[language, 100_000, "collisions-missing"]
            notes.append(f"{language.title()} missing lookup at 100,000 keys takes {collision / ordinary:.2f}× ordinary time with collisions.")
        return {"status": "BUSTED", "description": " ".join(notes), "conditions": conditions}
    elif slug == "compiler-opt-matters":
        for (language, size, task), cases in data:
            baseline, optimized = cases.values()
            ratio = median(baseline) / median(optimized)
            if language == "rust":
                matches.append(0.9 < 1 / ratio < 1.1)
            notes.append(f"{case_label(language, size, task)} · baseline / optimized: {ratio:.2f}×")
    elif slug == "string-concat":
        for (language, size, task), cases in data:
            alternatives = {key: value for key, value in cases.items() if key != "plus"}
            fastest = min(alternatives, key=lambda key: median(alternatives[key]))
            ratio = median(cases["plus"]) / median(alternatives[fastest])
            matches.append(ratio >= 1.10)
            notes.append(f"{case_label(language, size, task)} · + / {LABELS[fastest]}: {ratio:.2f}×")
    elif slug == "json-vs-binary":
        for (language, size, task), cases in data:
            json, binary = cases.values()
            ratio = median(json) / median(binary)
            # Treat a speed advantage or 10%+ smaller payload as a material reason to consider binary.
            matches.append(ratio < 1.10 and binary["bytes"] > json["bytes"] * 0.9)
            notes.append(f"{case_label(language, size, task)} · JSON / binary: {ratio:.2f}×, {json['bytes']:,} vs {binary['bytes']:,} bytes")
        notes.append("A smaller payload or faster direction can justify binary when interoperability permits")
    elif slug == "cache-aos-vs-soa":
        _, cases = data[0]
        ratio = median(cases["aos"]) / median(cases["soa"])
        matches.append(0.9 < 1 / ratio < 1.1)
        notes.append(f"For 1,000,000 eight-field records, array-of-structs / struct-of-arrays median: {ratio:.2f}×")
    elif slug == "sort-algorithm-choice":
        for (language, size, task), cases in data:
            winner = min(cases, key=lambda variant: median(cases[variant]))
            matches.append(winner == "stable")
            ratio = median(cases["stable"]) / median(cases[winner])
            notes.append(f"{case_label(language, size, task)}: {LABELS[winner]} wins (stable / winner {ratio:.2f}×)")
    description = ". ".join(note.rstrip(".") for note in notes) + "."
    return {"status": classify(matches), "description": description, "conditions": conditions}
