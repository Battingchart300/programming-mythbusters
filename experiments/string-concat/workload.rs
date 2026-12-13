use crate::{Emit, measure};
use std::hint::black_box;

pub fn run(emit: &mut Emit<'_>) {
    for size in [10_000, 100_000, 1_000_000] {
        let parts = vec!["0123456789abcdefghij"; size / 20];
        let plus = || {
            let mut text = String::new();
            for part in black_box(&parts) {
                text = text + part;
            }
            text
        };
        let join = || black_box(&parts).join("");
        let push = |capacity| {
            let mut text = String::with_capacity(capacity);
            for part in black_box(&parts) {
                text.push_str(part);
            }
            text
        };
        assert_eq!(plus(), join());
        assert_eq!(push(size), join());
        measure(emit, &format!("rust/{size}/concat/plus"), 0, plus);
        measure(emit, &format!("rust/{size}/concat/join"), 0, join);
        measure(emit, &format!("rust/{size}/concat/push"), 0, || push(0));
        measure(emit, &format!("rust/{size}/concat/reserved"), 0, || {
            push(size)
        });
    }
}
