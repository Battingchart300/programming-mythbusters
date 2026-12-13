#[path = "../support/criterion_config.rs"]
mod criterion_config;

use std::hint::black_box;

use rayon::prelude::*;

use programming_mythbusters::parallel::squares;

fn main() {
    let workers: u64 = std::env::var("MYTH_WORKERS")
        .map_or(2, |value| value.parse().expect("invalid worker count"));
    let pool = rayon::ThreadPoolBuilder::new()
        .num_threads(workers as usize)
        .build()
        .expect("could not start Rayon pool");
    let mut criterion = criterion_config::criterion();
    let mut group = criterion.benchmark_group("parallel");
    group.sampling_mode(criterion::SamplingMode::Flat);
    for (index, size) in [100_000_u64, 1_000_000, 10_000_000].into_iter().enumerate() {
        let chunks: Vec<_> = (0..workers)
            .map(|worker| (worker * size / workers, (worker + 1) * size / workers))
            .collect();
        let sequential = || squares((0, black_box(size)));
        let dispatch = |pool: &rayon::ThreadPool| {
            pool.install(|| {
                black_box(&chunks)
                    .par_iter()
                    .copied()
                    .map(squares)
                    .sum::<u128>()
            })
        };
        let parallel = || dispatch(&pool);
        let cold = || {
            rayon::ThreadPoolBuilder::new()
                .num_threads(workers as usize)
                .build_scoped(|thread| thread.run(), |pool| dispatch(pool))
                .expect("could not run scoped Rayon pool")
        };
        let n = u128::from(size);
        let expected = n * (n - 1) * (2 * n - 1) / 6;
        assert_eq!(sequential(), expected);
        assert_eq!(parallel(), expected);
        assert_eq!(cold(), expected);
        type Task<'a> = (&'static str, &'a dyn Fn() -> u128);
        let mut methods: [Task<'_>; 3] = [
            ("sequential", &sequential),
            ("parallel", &parallel),
            ("cold", &cold),
        ];
        methods.rotate_left(index);
        for (method, task) in methods {
            group.bench_function(format!("{size}/rust/{method}"), |b| {
                b.iter(|| black_box(task()));
            });
        }
    }
    group.finish();
    criterion.final_summary();
}
