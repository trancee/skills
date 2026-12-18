use vstd::prelude::*;

verus! {

fn half(n: u32) -> (pairs: u32)
    ensures
        2 * (pairs as int) <= n as int,
        (n as int) < 2 * (pairs as int) + 2,
{
    let mut left = n;
    let mut pairs = 0u32;
    while left >= 2
        invariant
            2 * (pairs as int) + left as int == n as int,
        decreases left,
    {
        left -= 2;
        pairs += 1;
    }
    pairs
}

}

fn main() {
    assert_eq!(half(0), 0);
    assert_eq!(half(1), 0);
    assert_eq!(half(8), 4);
    assert_eq!(half(9), 4);
}
