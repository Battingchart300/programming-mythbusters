use std::hint::black_box;

pub fn squares((start, end): (u64, u64)) -> u128 {
    (start..end)
        .map(|number| {
            let number = u128::from(black_box(number));
            number * number
        })
        .sum()
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn sums_contiguous_chunks_exactly() {
        assert_eq!(squares((0, 4)), 14);
        assert_eq!(squares((0, 2)) + squares((2, 4)), 14);
    }
}
