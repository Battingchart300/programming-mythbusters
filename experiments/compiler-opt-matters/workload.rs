use crate::{Emit, language, measure};
use std::hint::black_box;

pub fn run(emit: &mut Emit<'_>, variant: &str) {
    assert!(matches!(variant, "debug" | "release"));
    assert_eq!(cfg!(debug_assertions), variant == "debug");
    let values = language::input(language::SIZE);
    assert_eq!(language::primes(language::SIZE), (78_498, 999_983));
    measure(emit, &format!("rust/1000000/sort/{variant}"), 0, || {
        language::sort(black_box(&values))
    });
    measure(emit, &format!("rust/1000000/sieve/{variant}"), 0, || {
        language::primes(black_box(language::SIZE))
    });
}
