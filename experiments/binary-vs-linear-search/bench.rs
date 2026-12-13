#[path = "../support/criterion_config.rs"]
mod criterion_config;

use std::hint::black_box;

use programming_mythbusters::search::{binary, linear};

fn main() {
    let sizes = (1..=32).chain([
        48, 64, 80, 100, 160, 256, 512, 1_024, 4_096, 10_000, 65_536, 262_144, 1_000_000,
    ]);
    let mut criterion = criterion_config::criterion();
    let mut group = criterion.benchmark_group("search");
    group.sampling_mode(criterion::SamplingMode::Flat);
    for (size_index, size) in sizes.enumerate() {
        let values: Vec<u32> = (0..size).map(|number| number * 2).collect();
        for (case_index, (case, needle, expected)) in [
            ("start", 0, Some(0)),
            ("middle", size / 2 * 2, Some(size as usize / 2)),
            ("end", (size - 1) * 2, Some(size as usize - 1)),
            ("missing", size, None),
        ]
        .into_iter()
        .enumerate()
        {
            // The absent odd key sits near the middle of the even-valued array.
            let needle = if expected.is_none() {
                needle | 1
            } else {
                needle
            };
            assert_eq!(linear(&values, needle), expected);
            assert_eq!(binary(&values, needle), expected);
            let mut algorithms = [
                ("linear", linear as fn(&[u32], u32) -> Option<usize>),
                ("binary", binary),
            ];
            if (size_index + case_index) % 2 == 1 {
                algorithms.reverse();
            }
            for (method, search) in algorithms {
                group.bench_function(format!("{size}/{case}/{method}"), |b| {
                    b.iter(|| black_box(search(black_box(&values), black_box(needle))));
                });
            }
        }
    }
    group.finish();
    criterion.final_summary();
}
