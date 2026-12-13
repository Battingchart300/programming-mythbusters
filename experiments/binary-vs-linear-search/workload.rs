pub fn linear(values: &[u32], needle: u32) -> Option<usize> {
    values.iter().position(|&value| value == needle)
}

pub fn binary(values: &[u32], needle: u32) -> Option<usize> {
    let (mut low, mut high) = (0, values.len());
    while low < high {
        let middle = low + (high - low) / 2;
        match values[middle].cmp(&needle) {
            std::cmp::Ordering::Less => low = middle + 1,
            std::cmp::Ordering::Greater => high = middle,
            std::cmp::Ordering::Equal => return Some(middle),
        }
    }
    None
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn finds_every_position_and_rejects_missing_values() {
        let values = [2, 4, 6, 8, 10];
        for needle in 0..=12 {
            let expected = values.iter().position(|&value| value == needle);
            assert_eq!(binary(&values, needle), expected);
            assert_eq!(linear(&values, needle), expected);
        }
        assert_eq!(binary(&[], 0), None);
        assert_eq!(linear(&[], 0), None);
    }
}
