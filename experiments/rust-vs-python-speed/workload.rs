pub const SIZE: usize = 1_000_000;

pub fn input(size: usize) -> Vec<u32> {
    let mut state = 0x6845_u32;
    (0..size)
        .map(|_| {
            state = state.wrapping_mul(1_664_525).wrapping_add(1_013_904_223);
            state
        })
        .collect()
}

pub fn sort(values: &[u32]) -> (u32, u32, u32) {
    let mut sorted = values.to_vec();
    sorted.sort();
    (
        sorted[0],
        sorted[sorted.len() / 2],
        sorted[sorted.len() - 1],
    )
}

pub fn primes(limit: usize) -> (usize, usize) {
    let mut flags = vec![true; limit + 1];
    let mut candidate = 2;
    while candidate * candidate <= limit {
        if flags[candidate] {
            for multiple in (candidate * candidate..=limit).step_by(candidate) {
                flags[multiple] = false;
            }
        }
        candidate += 1;
    }
    let mut count = 0;
    let mut last = 0;
    for (number, &is_prime) in flags.iter().enumerate().skip(2) {
        if is_prime {
            count += 1;
            last = number;
        }
    }
    (count, last)
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn input_matches_python() {
        assert_eq!(input(3), [2_495_397_088, 1_864_747_711, 3_167_312_146]);
    }

    #[test]
    fn sort_and_sieve() {
        assert_eq!(sort(&[5, 1, 3, 0]), (0, 3, 5));
        assert_eq!(primes(0), (0, 0));
        assert_eq!(primes(10), (4, 7));
    }
}
