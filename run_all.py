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

from lab import EXPERIMENTS, ROOT, scoped_verdict, statistics_v2, validate_v2
from lab_v2 import STUDIES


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
        "python_recursion_limit": sys.getrecursionlimit(),
        "rustflags": os.environ.get("RUSTFLAGS", ""),
        "cargo_encoded_rustflags": os.environ.get("CARGO_ENCODED_RUSTFLAGS", ""),
    }


LEGACY_GROUPS = {
    "rust-vs-python-speed": "language",
    "binary-vs-linear-search": "search",
    "parallel-always-faster": "parallel",
}
SLUGS = tuple(EXPERIMENTS) + tuple(STUDIES)


def legacy_measurements(slug, temporary, env, rounds):
    group = LEGACY_GROUPS[slug]
    command = ["cargo", "bench", "--locked", "--offline", "--bench", group]
    if rounds == 10:
        command += ["--", "--sample-size", "10"]
    timed_command(command, env, temporary / "rust.log")
    measurements = collect_rust(Path(env["CRITERION_HOME"]))
    if group != "search":
        python_json = temporary / "python.json"
        command = [
            sys.executable, "-m", "pytest", "-p", "pytest_benchmark.plugin", "-o", "addopts=",
            "--benchmark-only", "--benchmark-disable-gc", "--benchmark-json", str(python_json),
            str(ROOT / "experiments" / slug),
        ]
        if rounds == 10:
            command += ["-p", "legacy_quick"]
        timed_command(command, env, temporary / "python.log")
        measurements.update(collect_python(python_json))
    return measurements


def new_measurements(slug, temporary, env, rounds):
    measurements = {}
    rust = ["cargo", "run", "--quiet", "--locked", "--offline"]
    python = [sys.executable]
    script = ["-B", str(ROOT / "measure_python.py"), slug, str(rounds)]
    optimized = ["--profile", "bench-o2", "--bin", "measure", "--", slug, str(rounds)]
    if slug == "compiler-opt-matters":
        commands = [
            ("Rust Instant, Cargo dev −O0", rust + ["--bin", "measure", "--", slug, str(rounds), "debug"]),
            ("Rust Instant, Cargo bench-o2", rust + optimized + ["release"]),
            ("Python perf_counter_ns", python + script + ["normal"]),
            ("Python perf_counter_ns, −O", python + ["-O"] + script + ["optimized"]),
        ]
    else:
        commands = [("Rust Instant, Cargo bench-o2", rust + optimized)]
        if STUDIES[slug].python:
            commands.append(("Python perf_counter_ns", python + script))
    for harness, command in commands:
        log = temporary / "measurements.jsonl"
        timed_command(command, env, log)
        for line in log.read_text(encoding="utf-8").splitlines():
            item = json.loads(line)
            key = item.pop("id")
            if key in measurements:
                raise ValueError(f"Duplicate measurement: {key}")
            measurements[key] = {"harness": harness, **item}
    return measurements


def warn_regressions(slug, current, baseline_path):
    if not baseline_path.is_file():
        print(f"::warning::{slug} has no committed baseline")
        return
    baseline = load_json(baseline_path)["measurements"]
    for key, case in current["measurements"].items():
        if key in baseline:
            before = baseline[key]["summary"]["median_ns"]
            ratio = case["summary"]["median_ns"] / before
            if ratio > 1.15:
                print(f"::warning::{slug} {key} median {ratio - 1:.1%} slower than reference")


def run(slugs, workers, machine_class, quick=False, check_regressions=False):
    rounds = 10 if quick else 30
    machine = machine_info(machine_class)
    output = ROOT / "target" / "mythbusters-quick" if quick else ROOT / "experiments"
    for slug in slugs:
        print(f"Running {slug} with {rounds} timed samples per case…", flush=True)
        started = datetime.now(timezone.utc).isoformat()
        with tempfile.TemporaryDirectory(prefix="mythbusters-") as directory:
            temporary = Path(directory)
            env = os.environ | {
                "CRITERION_HOME": str(temporary / "criterion"),
                "MYTH_WORKERS": str(workers),
                "PYTEST_DISABLE_PLUGIN_AUTOLOAD": "1",
                "PYTEST_ADDOPTS": "",
                "PYTHONOPTIMIZE": "",
                "CARGO_PROFILE_DEV_OPT_LEVEL": "0",
                "CARGO_PROFILE_BENCH_O2_OPT_LEVEL": "2",
                "CARGO_TERM_COLOR": "never",
            }
            collect = legacy_measurements if slug in EXPERIMENTS else new_measurements
            measurements = collect(slug, temporary, env, rounds)
        results = {
            "schema_version": 2,
            "slug": slug,
            "started_utc": started,
            "role": "quick" if quick else "local-run",
            "rounds": rounds,
            "machine": machine,
            "workers": workers,
            "measurements": {
                key: value | {"summary": statistics_v2(value["raw"], rounds)}
                for key, value in sorted(measurements.items())
            },
        }
        validate_v2(results)
        results["verdict"] = scoped_verdict(results)
        if check_regressions:
            warn_regressions(slug, results, ROOT / "experiments" / slug / "results.json")
        destination = output / slug / "results.json"
        destination.parent.mkdir(parents=True, exist_ok=True)
        temporary_result = destination.with_suffix(".json.tmp")
        temporary_result.write_text(json.dumps(results, indent=2, allow_nan=False) + "\n", encoding="utf-8")
        temporary_result.replace(destination)
        print(f"{slug}: {results['verdict']['status']}", flush=True)
        if not quick:
            from generate_site import write_readme
            write_readme(slug, results)
    if not quick:
        from generate_site import generate_site
        generate_site(allow_missing=len(slugs) == 1)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--only", choices=SLUGS, help="run one experiment")
    parser.add_argument("--quick", action="store_true", help="10 rounds in a separate output directory")
    parser.add_argument("--check-regressions", action="store_true", help="warn when quick medians regress")
    parser.add_argument("--workers", type=int, default=2, choices=range(1, 65),
                        metavar="1–64", help="legacy parallel pool size (default: 2)")
    parser.add_argument("--machine-class", default="Local computer", help="machine description")
    options = parser.parse_args()
    if options.check_regressions and not options.quick:
        parser.error("--check-regressions requires --quick")
    run((options.only,) if options.only else SLUGS, options.workers, options.machine_class,
        options.quick, options.check_regressions)


if __name__ == "__main__":
    main()
