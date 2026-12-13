#[path = "../support/criterion_config.rs"]
mod criterion_config;

use std::hint::black_box;

use programming_mythbusters::language::{SIZE, input, primes, sort};

fn main() {
    let values = input(SIZE);
    assert_eq!(input(3), [2_495_397_088, 1_864_747_711, 3_167_312_146]);
    assert_eq!(primes(SIZE), (78_498, 999_983));
    let mut criterion = criterion_config::criterion();
    let mut group = criterion.benchmark_group("language");
    group.sampling_mode(criterion::SamplingMode::Flat);
    group.bench_function("sort/rust", |b| {
        b.iter(|| black_box(sort(black_box(&values))));
    });
    group.bench_function("primes/rust", |b| {
        b.iter(|| black_box(primes(black_box(SIZE))));
    });
    group.finish();
    criterion.final_summary();
}
