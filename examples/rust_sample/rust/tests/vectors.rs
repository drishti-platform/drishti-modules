// Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>. All rights reserved.
// Proprietary: see the LICENSE file at the root of this repository.
//! The cases of `../vectors/*.jsonl`: expected values written from the definitions, not by this crate. Compared exactly (every
//! case is a selection or a row-order sum, so there is one right double).

use rust_sample::{group_sum, tail_stats, Error};

/// The text after `"key": `, up to the end of its value: a flat array, a string without quotes inside, or a number.
fn raw<'a>(line: &'a str, key: &str) -> &'a str {
    let mark = format!("\"{key}\": ");
    let rest = &line[line.find(&mark).unwrap_or_else(|| panic!("no {key} in {line}")) + mark.len()..];
    let end = if let Some(array) = rest.strip_prefix('[') {
        array.find(']').expect("a closed array") + 2
    } else if let Some(text) = rest.strip_prefix('"') {
        text.find('"').expect("a closed string") + 2
    } else {
        rest.find([',', '}']).expect("an end of the number")
    };
    &rest[..end]
}

fn number(line: &str, key: &str) -> f64 {
    raw(line, key).parse().expect("a number")
}

/// An array, `null` as a missing row.
fn array(line: &str, key: &str) -> Vec<Option<f64>> {
    let body = raw(line, key).trim_matches(['[', ']']);
    body.split(", ")
        .filter(|s| !s.is_empty())
        .map(|s| (s != "null").then(|| s.parse().expect("a number")))
        .collect()
}

/// Values and the Arrow validity bitmap of an array with missing rows (missing rows hold 0).
fn column(a: &[Option<f64>]) -> (Vec<f64>, Vec<u8>) {
    let mut bits = vec![0u8; a.len().div_ceil(8)];
    for (i, v) in a.iter().enumerate() {
        bits[i / 8] |= u8::from(v.is_some()) << (i % 8);
    }
    (a.iter().map(|v| v.unwrap_or(0.0)).collect(), bits)
}

fn cases(file: &str) -> impl Iterator<Item = &str> {
    file.lines().filter(|l| !l.trim().is_empty())
}

fn plain(a: Vec<Option<f64>>) -> Vec<f64> {
    a.into_iter().map(|v| v.expect("no null here")).collect()
}

#[test]
fn tail_stats_vectors() {
    let mut n = 0;
    for line in cases(include_str!("../../vectors/tail_stats.jsonl")) {
        let (pnl, validity) = column(&array(line, "pnl"));
        let got = tail_stats(&pnl, Some(&validity), number(line, "level")).expect("an answer");
        assert_eq!(got.loss, number(line, "loss"), "{line}");
        assert_eq!(got.tail, plain(array(line, "tail")), "{line}");
        n += 1;
    }
    assert_eq!(n, 7);
}

#[test]
fn group_sum_vectors() {
    let mut n = 0;
    for line in cases(include_str!("../../vectors/group_sum.jsonl")) {
        let (keys, key_validity) = column(&array(line, "keys"));
        let keys: Vec<u32> = keys.iter().map(|&k| k as u32).collect();
        let (values, value_validity) = column(&array(line, "values"));
        let groups = number(line, "groups") as i64;
        let got = group_sum(&keys, Some(&key_validity), groups, &values, Some(&value_validity)).expect("an answer");
        assert_eq!(got.sums, plain(array(line, "sums")), "{line}");
        let counts: Vec<i64> = plain(array(line, "counts")).iter().map(|&c| c as i64).collect();
        assert_eq!(got.counts, counts, "{line}");
        n += 1;
    }
    assert_eq!(n, 5);
}

fn words<T: std::fmt::Debug>(r: Result<T, Error>) -> String {
    match r {
        Err(Error::Domain(w)) => w,
        other => panic!("expected a refusal, got {other:?}"),
    }
}

#[test]
fn refusals() {
    for level in [0.0, 1.0, f64::NAN] {
        assert_eq!(words(tail_stats(&[1.0], None, level)), "level must be above 0 and below 1");
    }
    assert_eq!(words(tail_stats(&[], None, 0.99)), "pnl has no values");
    assert_eq!(words(tail_stats(&[1.0], Some(&[0]), 0.99)), "pnl has no values");
    assert_eq!(
        words(tail_stats(&[f64::NAN], None, 0.99)),
        "pnl holds a value that is not a finite number"
    );
    assert_eq!(words(group_sum(&[0], None, -1, &[1.0], None)), "groups must be from 0 to 1000000");
    assert_eq!(
        words(group_sum(&[0], None, 1_000_001, &[1.0], None)),
        "groups must be from 0 to 1000000"
    );
    assert_eq!(words(group_sum(&[0], None, 1, &[], None)), "keys and values differ in length");
    assert_eq!(words(group_sum(&[1], None, 1, &[1.0], None)), "a key is not below groups");
}
