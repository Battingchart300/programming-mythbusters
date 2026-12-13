use crate::{Emit, measure};
use std::hint::black_box;

#[repr(C)]
struct Item {
    fields: [u64; 8],
}

pub fn run(emit: &mut Emit<'_>) {
    let columns: [Vec<u64>; 8] = std::array::from_fn(|field| {
        (0..1_000_000_u64)
            .map(|index| index + field as u64)
            .collect()
    });
    let objects: Vec<_> = (0..1_000_000)
        .map(|index| Item {
            fields: std::array::from_fn(|field| columns[field][index]),
        })
        .collect();
    let aos = || {
        black_box(&objects)
            .iter()
            .map(|item| item.fields[0])
            .sum::<u64>()
    };
    let soa = || black_box(&columns[0]).iter().sum::<u64>();
    assert_eq!(aos(), 499_999_500_000);
    assert_eq!(aos(), soa());
    measure(emit, "rust/1000000/sum/aos", 0, aos);
    measure(emit, "rust/1000000/sum/soa", 0, soa);
}
