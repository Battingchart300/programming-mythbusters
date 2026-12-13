from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
import sys


def measure(emit, variant):
    if sys.flags.optimize != (variant == "optimized"):
        raise ValueError(f"Unexpected Python optimization level for {variant}")
    path = Path(__file__).resolve().parents[1] / "rust-vs-python-speed/test_language.py"
    spec = spec_from_file_location("original_language", path)
    original = module_from_spec(spec)
    spec.loader.exec_module(original)

    source = original.make_input(original.SIZE)
    if original.primes(original.SIZE) != (78_498, 999_983):
        raise ValueError("Sieve failed")
    emit(f"python/1000000/sort/{variant}", lambda: original.sort_integers(source))
    emit(f"python/1000000/sieve/{variant}", lambda: original.primes(original.SIZE))
