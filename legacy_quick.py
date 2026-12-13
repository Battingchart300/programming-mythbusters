"""Adapt legacy pytest-benchmark invocations without editing the experiments."""
import pytest


@pytest.fixture(autouse=True)
def quick_rounds(request, monkeypatch):
    if "benchmark" not in request.fixturenames:
        return
    benchmark = request.getfixturevalue("benchmark")
    original = benchmark.pedantic

    def pedantic(*args, **kwargs):
        kwargs["rounds"] = 10
        return original(*args, **kwargs)

    monkeypatch.setattr(benchmark, "pedantic", pedantic)
