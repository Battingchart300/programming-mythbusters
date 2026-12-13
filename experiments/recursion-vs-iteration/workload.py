import sys


def fib_rec(n):
    if n == 0:
        return 0, 1
    a, b = fib_rec(n - 1)
    return b, a + b


def fib_loop(n):
    a, b = 0, 1
    for _ in range(n):
        a, b = b, a + b
    return a


def factorial_rec(n):
    return 1 if n == 0 else n * factorial_rec(n - 1)


def factorial_loop(n):
    value = 1
    for i in range(1, n + 1):
        value *= i
    return value


def tree_rec(tree, index):
    if index >= len(tree):
        return 0
    return tree[index] + tree_rec(tree, 2 * index + 1) + tree_rec(tree, 2 * index + 2)


def tree_loop(tree):
    pending, value = [0], 0
    while pending:
        index = pending.pop()
        value += tree[index]
        left, right = 2 * index + 1, 2 * index + 2
        if right < len(tree):
            pending.append(right)
        if left < len(tree):
            pending.append(left)
    return value


def measure(emit, variant):
    if sys.getrecursionlimit() < 100:
        raise RuntimeError("Benchmark requires a Python recursion limit of at least 100")
    for n in (10, 30, 50):
        assert fib_rec(n)[0] == fib_loop(n)
        emit(f"python/{n}/fibonacci/loop", lambda: fib_loop(n))
        emit(f"python/{n}/fibonacci/recursive", lambda: fib_rec(n)[0])
    for n in (5, 12, 20):
        assert factorial_rec(n) == factorial_loop(n)
        emit(f"python/{n}/factorial/loop", lambda: factorial_loop(n))
        emit(f"python/{n}/factorial/recursive", lambda: factorial_rec(n))
    for n in (31, 255, 1023):
        tree = list(range(1, n + 1))
        assert tree_rec(tree, 0) == tree_loop(tree)
        emit(f"python/{n}/tree/loop", lambda: tree_loop(tree))
        emit(f"python/{n}/tree/recursive", lambda: tree_rec(tree, 0))
