pub const CREDIT: &str = "Made by PTS6845 — https://battingchart300.github.io";

#[path = "../experiments/rust-vs-python-speed/workload.rs"]
pub mod language;

#[path = "../experiments/binary-vs-linear-search/workload.rs"]
pub mod search;

#[path = "../experiments/parallel-always-faster/workload.rs"]
pub mod parallel;

#[path = "../experiments/compiler-opt-matters/workload.rs"]
pub mod compiler_opt;
#[path = "../experiments/json-vs-binary/workload.rs"]
pub mod encoding;
#[path = "../experiments/hashmap-always-o1/workload.rs"]
pub mod hashmap;
#[path = "../experiments/cache-aos-vs-soa/workload.rs"]
pub mod layout;
#[path = "../experiments/linked-list-vs-array/workload.rs"]
pub mod linked_list;
#[path = "../experiments/recursion-vs-iteration/workload.rs"]
pub mod recursion;
#[path = "../experiments/sort-algorithm-choice/workload.rs"]
pub mod sort_choice;
#[path = "../experiments/string-concat/workload.rs"]
pub mod string_concat;

use std::hint::black_box;
use std::time::Instant;

pub type Emit<'a> = dyn FnMut(&str, usize, &mut dyn FnMut(usize) -> u64) + 'a;

fn measure<T>(emit: &mut Emit<'_>, id: &str, bytes: usize, mut task: impl FnMut() -> T) {
    emit(id, bytes, &mut |count| {
        let start = Instant::now();
        for _ in 0..count {
            black_box(task());
        }
        start.elapsed().as_nanos() as u64
    });
}
