use crate::{Emit, measure};
use std::collections::HashMap;
use std::hash::{Hash, Hasher};
use std::hint::black_box;

#[derive(Clone, Copy, PartialEq, Eq)]
struct Key {
    value: u64,
    group: u64,
}

impl Hash for Key {
    fn hash<H: Hasher>(&self, state: &mut H) {
        self.group.hash(state);
    }
}

pub fn run(emit: &mut Emit<'_>) {
    for size in [10, 100, 10_000, 100_000] {
        for (regime, width) in [("ordinary", 1), ("collisions", 256)] {
            let key = |value| Key {
                value,
                group: value / width,
            };
            let values: Vec<_> = (0..size).map(key).collect();
            let map: HashMap<_, _> = values.iter().copied().map(|value| (value, ())).collect();
            let missing = if width == 1 {
                key(size)
            } else {
                Key {
                    value: size,
                    group: (size - 1) / width,
                }
            };
            for (position, needle, expected) in [
                ("first", values[0], true),
                ("last", values[values.len() - 1], true),
                ("missing", missing, false),
            ] {
                let base = format!("rust/{size}/{regime}-{position}");
                assert_eq!(map.contains_key(&needle), expected);
                assert_eq!(values.contains(&needle), expected);
                measure(emit, &format!("{base}/linear"), 0, || {
                    black_box(&values).contains(&black_box(needle))
                });
                measure(emit, &format!("{base}/map"), 0, || {
                    black_box(&map).contains_key(&black_box(needle))
                });
            }
        }
    }
}
