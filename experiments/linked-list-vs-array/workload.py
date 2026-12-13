from collections import deque
from time import perf_counter_ns


def measure(emit, variant):
    for size in (1_000, 100_000, 1_000_000):
        array = [1] * (size + 64)
        del array[size:]
        queue = deque([1] * size)
        for name, sequence, put, take in (
            ("list", array, lambda: array.insert(0, 1), lambda: array.pop(0)),
            ("deque", queue, lambda: queue.appendleft(1), queue.popleft),
        ):
            for operation, action, restore in (("insert", put, take), ("delete", take, put)):
                def batch(count):
                    elapsed = 0
                    while count:
                        group = min(count, 64)
                        start = perf_counter_ns()
                        for _ in range(group):
                            action()
                        elapsed += perf_counter_ns() - start
                        for _ in range(group):
                            restore()
                        count -= group
                    return elapsed

                emit.batch(f"python/{size}/{operation}/{name}", batch)
            emit(f"python/{size}/traverse/{name}", lambda: sum(sequence))
            assert len(sequence) == sum(sequence) == size
