import multiprocessing
import os

import pytest


def squares(bounds):
    start, end = bounds
    return sum(number * number for number in range(start, end))


def pool_squares(pool, chunks):
    return sum(pool.map(squares, chunks, chunksize=1))


def cold_squares(workers, chunks):
    with multiprocessing.get_context("spawn").Pool(workers) as pool:
        return pool_squares(pool, chunks)


def test_sum_of_squares():
    assert squares((0, 4)) == 14
    assert squares((0, 2)) + squares((2, 4)) == 14


@pytest.mark.parametrize(
    ("size", "method"),
    [
        (size, method)
        for size, order in [
            (100_000, ("sequential", "parallel", "cold")),
            (1_000_000, ("parallel", "cold", "sequential")),
            (10_000_000, ("cold", "sequential", "parallel")),
        ]
        for method in order
    ],
)
def test_parallel_benchmark(benchmark, size, method):
    workers = int(os.environ.get("MYTH_WORKERS", "2"))
    chunks = [(i * size // workers, (i + 1) * size // workers) for i in range(workers)]
    options = dict(rounds=30, warmup_rounds=3)
    if method == "sequential":
        result = benchmark.pedantic(squares, args=((0, size),), **options)
    elif method == "cold":
        result = benchmark.pedantic(cold_squares, args=(workers, chunks), **options)
    else:
        with multiprocessing.get_context("spawn").Pool(workers) as pool:
            result = benchmark.pedantic(pool_squares, args=(pool, chunks), **options)

    assert result == size * (size - 1) * (2 * size - 1) // 6
