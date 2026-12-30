// Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>. All rights reserved.
// Proprietary: see the LICENSE file at the root of this repository.
//! Two sample kernels, written as plain functions over slices: no I/O, no clock, no randomness, no threads, no `unsafe`.
//! The same inputs give the same bits on every machine.
#![forbid(unsafe_code)]

/// Why a kernel did not answer.
#[derive(Debug, Clone, PartialEq, Eq)]
pub enum Error {
    /// A value outside the function's domain, in words.
    Domain(String),
    /// The memory for the answer could not be had.
    OutOfMemory,
}

/// The most groups [`group_sum`] makes.
pub const MAX_GROUPS: usize = 1_000_000;

/// The lower tail of a P&L vector (gains positive).
#[derive(Debug, Clone, PartialEq)]
pub struct TailStats {
    /// The k-th worst value reported as a loss.
    pub loss: f64,
    /// The k worst values as supplied, worst first.
    pub tail: Vec<f64>,
}

fn room<T>(n: usize) -> Result<Vec<T>, Error> {
    let mut v = Vec::new();
    v.try_reserve_exact(n).map_err(|_| Error::OutOfMemory)?;
    Ok(v)
}

fn domain<T>(words: &str) -> Result<T, Error> {
    Err(Error::Domain(words.to_string()))
}

/// Whether row `i` has a value under an Arrow validity bitmap (bit 0 of byte 0 is row 0; no bitmap means every row).
///
/// Precondition: a bitmap holds at least `i / 8 + 1` bytes, or this panics. Callers of the public functions give one bit per row
/// (`rows.div_ceil(8)` bytes), as the ABI crate does for every column it reads.
fn present(validity: Option<&[u8]>, i: usize) -> bool {
    validity.is_none_or(|b| b[i / 8] >> (i % 8) & 1 == 1)
}

/// Historical tail of `pnl` at confidence `level` (0 < level < 1), over the present values only.
///
/// With the `n` values sorted ascending and the tail size `t = n (1 - level)`, snapped to the nearest integer when within
/// `1e-9 max(1, t)` of it: `k = max(1, ceil t)`, `loss = -s[k-1]` and `tail = s[0 .. k]`.
///
/// This is a sample's own rule, to show how a kernel is written; it is not Drishti's VaR. A `validity` bitmap needs one bit per
/// value of `pnl`.
pub fn tail_stats(pnl: &[f64], validity: Option<&[u8]>, level: f64) -> Result<TailStats, Error> {
    if !(level > 0.0 && level < 1.0) {
        return domain("level must be above 0 and below 1");
    }
    let mut s: Vec<f64> = room(pnl.len())?;
    for (i, &x) in pnl.iter().enumerate() {
        if present(validity, i) {
            if !x.is_finite() {
                return domain("pnl holds a value that is not a finite number");
            }
            s.push(x);
        }
    }
    if s.is_empty() {
        return domain("pnl has no values");
    }
    // unstable is enough: values that compare equal under total_cmp have the same bits
    s.sort_unstable_by(f64::total_cmp);
    let mut t = s.len() as f64 * (1.0 - level);
    let nearest = t.round_ties_even();
    if (t - nearest).abs() <= 1e-9 * t.max(1.0) {
        t = nearest;
    }
    let k = (t.ceil() as usize).clamp(1, s.len());
    let loss = -s[k - 1];
    s.truncate(k);
    Ok(TailStats { loss, tail: s })
}

/// Sums and counts by group code.
#[derive(Debug, Clone, PartialEq)]
pub struct GroupSums {
    /// One sum per group code, added in row order; 0 for a group with no rows.
    pub sums: Vec<f64>,
    /// The rows added to each group.
    pub counts: Vec<i64>,
}

/// Adds `values` into the group named by `keys` (codes `0 .. groups`). A row with a missing key or a missing value is left out.
/// A validity bitmap needs one bit per row.
pub fn group_sum(
    keys: &[u32],
    key_validity: Option<&[u8]>,
    groups: i64,
    values: &[f64],
    value_validity: Option<&[u8]>,
) -> Result<GroupSums, Error> {
    let groups = match usize::try_from(groups) {
        Ok(g) if g <= MAX_GROUPS => g,
        _ => return domain("groups must be from 0 to 1000000"),
    };
    if keys.len() != values.len() {
        return domain("keys and values differ in length");
    }
    let mut sums: Vec<f64> = room(groups)?;
    sums.resize(groups, 0.0);
    let mut counts: Vec<i64> = room(groups)?;
    counts.resize(groups, 0);
    for (i, (&key, &value)) in keys.iter().zip(values).enumerate() {
        if !present(key_validity, i) || !present(value_validity, i) {
            continue;
        }
        let g = key as usize;
        if g >= groups {
            return domain("a key is not below groups");
        }
        sums[g] += value;
        counts[g] += 1;
    }
    Ok(GroupSums { sums, counts })
}
