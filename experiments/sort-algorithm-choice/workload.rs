use crate::{Emit, language};
use std::hint::black_box;
use std::time::Instant;

pub fn insertion_sort(values: &mut [u32]) {
    const BLOCK: usize = 512;
    let mut blocks = vec![Vec::with_capacity(BLOCK + 1)];
    for &value in values.iter() {
        let block_index = blocks
            .partition_point(|block| block.last().is_some_and(|&last| last <= value))
            .min(blocks.len() - 1);
        let block = &mut blocks[block_index];
        let position = block.partition_point(|&item| item <= value);
        block.insert(position, value);
        if block.len() > BLOCK {
            let right = block.split_off(BLOCK / 2);
            blocks.insert(block_index + 1, right);
        }
    }
    for (destination, source) in values.iter_mut().zip(blocks.into_iter().flatten()) {
        *destination = source;
    }
}

pub fn run(emit: &mut Emit<'_>) {
    type Sort = fn(&mut [u32]);
    let algorithms: [(&str, Sort); 3] = [
        ("stable", <[u32]>::sort),
        ("unstable", <[u32]>::sort_unstable),
        ("insertion", insertion_sort),
    ];
    for size in [100, 10_000, 1_000_000] {
        let random = language::input(size);
        let reverse: Vec<_> = (0..size as u32).rev().collect();
        let mut nearly: Vec<_> = (0..size as u32).collect();
        for index in (0..size - 1).step_by(100) {
            nearly.swap(index, index + 1);
        }
        for (pattern, values) in [
            ("random", random),
            ("nearly-sorted", nearly),
            ("reverse", reverse),
        ] {
            let mut expected = values.clone();
            expected.sort_unstable();
            for (name, sort) in algorithms {
                let mut workspace = values.clone();
                let mut checked = false;
                emit(&format!("rust/{size}/{pattern}/{name}"), 0, &mut |count| {
                    let mut elapsed = 0;
                    for _ in 0..count {
                        workspace.copy_from_slice(&values);
                        let start = Instant::now();
                        sort(black_box(&mut workspace));
                        elapsed += start.elapsed().as_nanos() as u64;
                        if !checked {
                            assert_eq!(workspace, expected);
                            checked = true;
                        }
                    }
                    elapsed
                });
            }
        }
    }
}

#[cfg(test)]
mod tests {
    use super::insertion_sort;

    #[test]
    fn inserts_duplicate_values_in_order() {
        let mut values = [5, 2, 2, 7, 0, 2];
        insertion_sort(&mut values);
        assert_eq!(values, [0, 2, 2, 2, 5, 7]);
        let mut values: Vec<_> = (0..4096).rev().map(|value| value / 2).collect();
        let mut expected = values.clone();
        expected.sort_unstable();
        insertion_sort(&mut values);
        assert_eq!(values, expected);
    }
}
