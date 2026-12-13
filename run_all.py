"""Run all three experiments serially and regenerate their reports."""

import argparse
from datetime import datetime, timezone
from importlib.metadata import version
import json
import os
from pathlib import Path
import platform
import subprocess
import sys
import tempfile

import cpuinfo

from generate_site import generate_site, write_readme
from lab import EXPERIMENTS, ROOT, summarize, validate, verdict


def load_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def timed_command(command, env, log):
    with log.open("wb") as stream:
        completed = subprocess.run(
            command, cwd=ROOT, env=env, stdout=stream, stderr=subprocess.STDOUT
        )
    if completed.returncode:
        print(log.read_text(encoding="utf-8", errors="replace"), file=sys.stderr)
        completed.check_returncode()


def collect_rust(directory):
    measurements = {}
    for path in directory.rglob("new/sample.json"):
        identifier = load_json(path.with_name("benchmark.json"))["full_id"]
        sample = load_json(path)
        iterations = [int(value) for value in sample["iters"]]
        assert iterations == sample["iters"]
        assert sample["sampling_mode"] == "Flat"
        if identifier in measurements:
            raise ValueError(f"Duplicate measurement: {identifier}")
        measurements[identifier] = {
            "harness": "Criterion.rs 0.7.0",
            "raw": {"unit": "ns", "elapsed": sample["times"], "iterations": iterations},
        }
    return measurements


def collect_python(path):
    measurements = {}
    for benchmark in load_json(path)["benchmarks"]:
        stats = benchmark["stats"]
        params = benchmark["params"]
        if "task" in params:
            identifier = f"language/{params['task']}/python"
        else:
            identifier = f"parallel/{params['size']}/python/{params['method']}"
        if identifier in measurements:
            raise ValueError(f"Duplicate measurement: {identifier}")
        measurements[identifier] = {
            "harness": f"pytest-benchmark {version('pytest-benchmark')}",
            "raw": {
                "unit": "s",
                "elapsed": stats["data"],
                "iterations": [stats["iterations"]] * len(stats["data"]),
            },
        }
    return measurements


def machine_info(machine_class):
    logical_cpus = (
        len(os.sched_getaffinity(0)) if hasattr(os, "sched_getaffinity") else os.cpu_count()
    )
    quota = None
    cpu_max = Path("/sys/fs/cgroup/cpu.max")
    if cpu_max.is_file():
        limit, period = cpu_max.read_text().split()
        if limit != "max":
            quota = int(limit) / int(period)
    rust = subprocess.check_output(["rustc", "-vV"], cwd=ROOT, text=True)
    return {
        "class": machine_class,
        "cpu": cpuinfo.get_cpu_info().get("brand_raw", platform.processor() or platform.machine()),
        "logical_cpus": logical_cpus,
        "cpu_quota": quota,
        "architecture": platform.machine(),
        "os": platform.platform(),
        "rust": rust.splitlines()[0],
        "rust_verbose": rust.strip(),
        "python": f"{platform.python_implementation()} {platform.python_version()}",
        "rustflags": os.environ.get("RUSTFLAGS", ""),
        "cargo_encoded_rustflags": os.environ.get("CARGO_ENCODED_RUSTFLAGS", ""),
    }


def run(workers, machine_class):
    started = datetime.now(timezone.utc).isoformat()
    machine = machine_info(machine_class)
    with tempfile.TemporaryDirectory(prefix="mythbusters-") as directory:
        temporary = Path(directory)
        criterion = temporary / "criterion"
        python_json = temporary / "python.json"
        log = temporary / "benchmark.log"
        env = os.environ | {
            "CRITERION_HOME": str(criterion),
            "MYTH_WORKERS": str(workers),
            "PYTEST_DISABLE_PLUGIN_AUTOLOAD": "1",
        }
        print("Running Rust benchmarks (language, search and parallel)…", flush=True)
        for bench in ("language", "search", "parallel"):
            timed_command(["cargo", "bench", "--locked", "--offline", "--bench", bench], env, log)
        print("Running Python benchmarks (language and parallel)…", flush=True)
        timed_command(
            [sys.executable, "-m", "pytest", "-p", "pytest_benchmark.plugin", "-o", "addopts=",
             "--benchmark-only", "--benchmark-disable-gc", "--benchmark-json", str(python_json)],
            env, log,
        )
        measurements = collect_rust(criterion) | collect_python(python_json)

    results_by_slug = {}
    for slug, group in zip(EXPERIMENTS, ("language", "search", "parallel"), strict=True):
        results = {
            "schema_version": 1,
            "slug": slug,
            "started_utc": started,
            "role": "indicative-ci" if os.environ.get("GITHUB_ACTIONS") == "true" else "local-run",
            "machine": machine,
            "workers": workers,
            "measurements": {
                key: value | {"summary": summarize(value["raw"])}
                for key, value in sorted(measurements.items()) if key.startswith(f"{group}/")
            },
        }
        validate(slug, results)
        results["verdict"] = verdict(results)
        results_by_slug[slug] = results
        print(f"{slug}: {results['verdict']['status']}", flush=True)

    for slug, results in results_by_slug.items():
        path = ROOT / "experiments" / slug / "results.json"
        path.write_text(json.dumps(results, indent=2, allow_nan=False) + "\n", encoding="utf-8")
        write_readme(slug, results)
    generate_site()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--workers", type=int, default=2, choices=range(1, 65),
                        metavar="1–64", help="pool size (default: 2)")
    parser.add_argument("--machine-class", default="Local computer",
                        help="machine description, e.g. Windows 11 desktop")
    options = parser.parse_args()
    run(options.workers, options.machine_class)


if __name__ == "__main__":
    main()
