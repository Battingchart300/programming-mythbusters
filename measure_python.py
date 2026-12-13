"""Run one Python workload in an isolated interpreter."""

import gc
from importlib.util import module_from_spec, spec_from_file_location
import json
from pathlib import Path
import sys
from time import perf_counter_ns


class Measure:
    def __init__(self, samples):
        self.samples = samples

    def batch(self, identifier, task, size=0):
        warmup = perf_counter_ns()
        initial = max(task(1), 1)
        iterations = max(1, min(100_000, 1_000_000 // initial))
        while perf_counter_ns() - warmup < 15_000_000:
            task(iterations)
        print(json.dumps({
            "id": identifier,
            "bytes": size,
            "raw": {
                "unit": "ns",
                "elapsed": [task(iterations) for _ in range(self.samples)],
                "iterations": [iterations] * self.samples,
            },
        }))

    def __call__(self, identifier, task, size=0):
        def batch(count):
            start = perf_counter_ns()
            for _ in range(count):
                task()
            return perf_counter_ns() - start

        self.batch(identifier, batch, size)


if __name__ == "__main__":
    slug, samples, *variant = sys.argv[1:]
    path = Path(__file__).resolve().parent / "experiments" / slug / "workload.py"
    spec = spec_from_file_location("workload", path)
    workload = module_from_spec(spec)
    spec.loader.exec_module(workload)
    gc.disable()
    workload.measure(Measure(int(samples)), variant[0] if variant else "")
