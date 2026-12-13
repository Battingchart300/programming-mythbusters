import sys


def measure(emit, variant):
    for size in (10, 100, 10_000, 100_000):
        for regime, width in (("ordinary", 1), ("collisions", 256)):
            def key(i):
                return i // width + (i % width) * sys.hash_info.modulus

            values = [key(i) for i in range(size)]
            index = dict.fromkeys(values)
            missing = size if width == 1 else (size - 1) // width + width * sys.hash_info.modulus
            for position, needle, expected in (
                ("first", values[0], True), ("last", values[-1], True), ("missing", missing, False)
            ):
                assert (needle in values) == (needle in index) == expected
                base = f"python/{size}/{regime}-{position}"
                emit(f"{base}/linear", lambda: needle in values)
                emit(f"{base}/map", lambda: needle in index)
