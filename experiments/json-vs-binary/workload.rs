use crate::{Emit, measure};
use serde::{Deserialize, Serialize};
use std::hint::black_box;

#[derive(Debug, Deserialize, PartialEq, Serialize)]
struct Record {
    id: u32,
    value: i64,
    active: bool,
}

pub fn run(emit: &mut Emit<'_>) {
    let records: Vec<_> = (0..10_000)
        .map(|id| Record {
            id,
            value: i64::from(id) * 1237 - 50_000,
            active: id % 2 == 0,
        })
        .collect();
    let json = serde_json::to_vec(&records).unwrap();
    let binary = bincode::serialize(&records).unwrap();
    assert_eq!(
        serde_json::from_slice::<Vec<Record>>(&json).unwrap(),
        records
    );
    assert_eq!(
        bincode::deserialize::<Vec<Record>>(&binary).unwrap(),
        records
    );
    measure(emit, "rust/10000/encode/json", json.len(), || {
        serde_json::to_vec(black_box(&records)).unwrap()
    });
    measure(emit, "rust/10000/encode/binary", binary.len(), || {
        bincode::serialize(black_box(&records)).unwrap()
    });
    measure(emit, "rust/10000/decode/json", json.len(), || {
        serde_json::from_slice::<Vec<Record>>(black_box(&json)).unwrap()
    });
    measure(emit, "rust/10000/decode/binary", binary.len(), || {
        bincode::deserialize::<Vec<Record>>(black_box(&binary)).unwrap()
    });
}
