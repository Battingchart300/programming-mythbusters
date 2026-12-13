import math

import pytest

SIZE = 1_000_000


def make_input(size):
    state = 0x6845
    values = []
    for _ in range(size):
        state = (state * 1_664_525 + 1_013_904_223) & 0xFFFFFFFF
        values.append(state)
    return values


def sort_integers(values):
    result = values.copy()
    result.sort()
    return result[0], result[len(result) // 2], result[-1]


def primes(limit):
    flags = bytearray(b"\x01") * (limit + 1)
    for candidate in range(2, math.isqrt(limit) + 1):
        if flags[candidate]:
            for multiple in range(candidate * candidate, limit + 1, candidate):
                flags[multiple] = 0

    count = last = 0
    for number in range(2, limit + 1):
        if flags[number]:
            count += 1
            last = number
    return count, last


def test_language_algorithms():
    assert make_input(3) == [2_495_397_088, 1_864_747_711, 3_167_312_146]
    assert sort_integers([5, 1, 3, 0]) == (0, 3, 5)
    assert primes(0) == (0, 0)
    assert primes(10) == (4, 7)


@pytest.mark.parametrize("task", ["sort", "primes"])
def test_language_benchmark(benchmark, task):
    if task == "sort":
        source = make_input(SIZE)
        actual = benchmark.pedantic(
            sort_integers, args=(source,), rounds=30, warmup_rounds=3
        )
        expected = sorted(source)
        assert actual == (expected[0], expected[SIZE // 2], expected[-1])
    else:
        actual = benchmark.pedantic(primes, args=(SIZE,), rounds=30, warmup_rounds=3)
        assert actual == (78_498, 999_983)
