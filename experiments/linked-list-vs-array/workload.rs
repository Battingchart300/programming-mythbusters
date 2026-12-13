use crate::{Emit, measure};
use std::collections::LinkedList;
use std::hint::black_box;
use std::time::Instant;

fn edits(emit: &mut Emit<'_>, id: &str, insert: bool, mut edit: impl FnMut(bool)) {
    emit(id, 0, &mut |mut count| {
        let mut elapsed = 0;
        while count > 0 {
            let group = count.min(64);
            let start = Instant::now();
            for _ in 0..group {
                edit(insert);
            }
            elapsed += start.elapsed().as_nanos() as u64;
            for _ in 0..group {
                edit(!insert);
            }
            count -= group;
        }
        elapsed
    });
}

pub fn run(emit: &mut Emit<'_>) {
    for size in [1_000, 100_000, 1_000_000] {
        let mut array = Vec::with_capacity(size + 64);
        array.resize(size, 1_u64);
        let mut linked: LinkedList<_> = (0..size).map(|_| 1_u64).collect();
        for (operation, insert) in [("insert", true), ("delete", false)] {
            edits(
                emit,
                &format!("rust/{size}/{operation}/vec"),
                insert,
                |add| {
                    if add {
                        array.insert(0, black_box(1));
                    } else {
                        black_box(array.remove(0));
                    }
                },
            );
            edits(
                emit,
                &format!("rust/{size}/{operation}/linked"),
                insert,
                |add| {
                    if add {
                        linked.push_front(black_box(1));
                    } else {
                        black_box(linked.pop_front().unwrap());
                    }
                },
            );
        }
        measure(emit, &format!("rust/{size}/traverse/vec"), 0, || {
            black_box(&array).iter().sum::<u64>()
        });
        measure(emit, &format!("rust/{size}/traverse/linked"), 0, || {
            black_box(&linked).iter().sum::<u64>()
        });
        assert_eq!(array.len(), linked.len());
        assert_eq!(array.iter().sum::<u64>(), linked.iter().sum::<u64>());
    }
}
