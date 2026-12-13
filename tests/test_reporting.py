import json

import pytest

from lab import median_interval, statistics_v2
from run_all import warn_regressions


@pytest.mark.parametrize(("size", "bounds"), [(10, [2, 9]), (30, [10, 21])])
def test_median_interval_uses_conservative_order_statistics(size, bounds):
    assert median_interval(list(range(size, 0, -1))) == bounds


def test_statistics_normalize_elapsed_batches():
    raw = {"unit": "ns", "elapsed": [2 * time for time in range(1, 11)], "iterations": [2] * 10}
    summary = statistics_v2(raw, 10)
    assert summary["median_ns"] == 5.5
    assert summary["p95_ns"] == 10
    assert summary["median_ci95_ns"] == [2, 9]
    with pytest.raises(ValueError):
        statistics_v2(raw, 30)


def test_regression_warns_only_above_threshold(tmp_path, capsys):
    baseline = tmp_path / "results.json"

    def values(first, second):
        return {"measurements": {
            "first": {"summary": {"median_ns": first}},
            "second": {"summary": {"median_ns": second}},
        }}

    baseline.write_text(json.dumps(values(100, 100)), encoding="utf-8")
    warn_regressions("example", values(115, 116), baseline)
    output = capsys.readouterr().out
    assert output.count("::warning::") == 1
    assert "second median 16.0% slower" in output
