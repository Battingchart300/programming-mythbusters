use programming_mythbusters::{
    compiler_opt, encoding, hashmap, layout, linked_list, recursion, sort_choice, string_concat,
};
use std::time::Instant;

fn main() {
    let mut args = std::env::args().skip(1);
    let slug = args.next().expect("expected experiment slug");
    let samples: usize = args
        .next()
        .expect("expected sample count")
        .parse()
        .expect("invalid sample count");
    let variant = args.next().unwrap_or_default();
    assert!(matches!(samples, 10 | 30));
    let mut emit = |id: &str, bytes: usize, batch: &mut dyn FnMut(usize) -> u64| {
        let start = Instant::now();
        let initial = batch(1).max(1);
        let count = (1_000_000 / initial).clamp(1, 100_000) as usize;
        while start.elapsed().as_millis() < 15 {
            batch(count);
        }
        let times: Vec<_> = (0..samples).map(|_| batch(count)).collect();
        println!(
            "{}",
            serde_json::json!({"id": id, "bytes": bytes, "raw": {
                "unit": "ns", "elapsed": times, "iterations": vec![count; samples]
            }})
        );
    };
    match slug.as_str() {
        "linked-list-vs-array" => linked_list::run(&mut emit),
        "recursion-vs-iteration" => recursion::run(&mut emit),
        "hashmap-always-o1" => hashmap::run(&mut emit),
        "compiler-opt-matters" => compiler_opt::run(&mut emit, &variant),
        "string-concat" => string_concat::run(&mut emit),
        "json-vs-binary" => encoding::run(&mut emit),
        "cache-aos-vs-soa" => layout::run(&mut emit),
        "sort-algorithm-choice" => sort_choice::run(&mut emit),
        _ => panic!("unknown experiment: {slug}"),
    }
}
