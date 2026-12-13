use crate::{Emit, measure};
use std::hint::black_box;

fn fib_rec(n: u64) -> (u64, u64) {
    if n == 0 {
        return (0, 1);
    }
    let (a, b) = fib_rec(n - 1);
    (b, a + b)
}

fn fib_tail(n: u64, a: u64, b: u64) -> u64 {
    if n == 0 { a } else { fib_tail(n - 1, b, a + b) }
}

fn factorial_rec(n: u64) -> u64 {
    if n == 0 { 1 } else { n * factorial_rec(n - 1) }
}

fn factorial_tail(n: u64, value: u64) -> u64 {
    if n == 0 {
        value
    } else {
        factorial_tail(n - 1, n * value)
    }
}

fn tree_rec(tree: &[u64], index: usize) -> u64 {
    tree.get(index).map_or(0, |value| {
        value + tree_rec(tree, 2 * index + 1) + tree_rec(tree, 2 * index + 2)
    })
}

fn tree_tail(tree: &[u64], mut stack: Vec<usize>, value: u64) -> u64 {
    let Some(index) = stack.pop() else {
        return value;
    };
    push_children(tree.len(), &mut stack, index);
    tree_tail(tree, stack, value + tree[index])
}

fn push_children(length: usize, stack: &mut Vec<usize>, index: usize) {
    for child in [2 * index + 2, 2 * index + 1] {
        if child < length {
            stack.push(child);
        }
    }
}

fn tree_loop(tree: &[u64]) -> u64 {
    let (mut stack, mut value) = (vec![0], 0);
    while let Some(index) = stack.pop() {
        value += tree[index];
        push_children(tree.len(), &mut stack, index);
    }
    value
}

pub fn run(emit: &mut Emit<'_>) {
    for n in [10, 30, 50] {
        let iterative = || (0..black_box(n)).fold((0, 1), |(a, b), _| (b, a + b)).0;
        let recursive = || fib_rec(black_box(n)).0;
        let tail = || fib_tail(black_box(n), 0, 1);
        assert_eq!(iterative(), recursive());
        assert_eq!(iterative(), tail());
        measure(emit, &format!("rust/{n}/fibonacci/loop"), 0, iterative);
        measure(emit, &format!("rust/{n}/fibonacci/recursive"), 0, recursive);
        measure(emit, &format!("rust/{n}/fibonacci/tail"), 0, tail);
    }
    for n in [5, 12, 20] {
        let iterative = || (1..=black_box(n)).product::<u64>();
        let recursive = || factorial_rec(black_box(n));
        let tail = || factorial_tail(black_box(n), 1);
        assert_eq!(iterative(), recursive());
        assert_eq!(iterative(), tail());
        measure(emit, &format!("rust/{n}/factorial/loop"), 0, iterative);
        measure(emit, &format!("rust/{n}/factorial/recursive"), 0, recursive);
        measure(emit, &format!("rust/{n}/factorial/tail"), 0, tail);
    }
    for n in [31, 255, 1023] {
        let tree: Vec<_> = (1..=n).collect();
        let iterative = || tree_loop(black_box(&tree));
        let recursive = || tree_rec(black_box(&tree), 0);
        let tail = || tree_tail(black_box(&tree), vec![0], 0);
        assert_eq!(iterative(), recursive());
        assert_eq!(iterative(), tail());
        measure(emit, &format!("rust/{n}/tree/loop"), 0, iterative);
        measure(emit, &format!("rust/{n}/tree/recursive"), 0, recursive);
        measure(emit, &format!("rust/{n}/tree/tail"), 0, tail);
    }
}
