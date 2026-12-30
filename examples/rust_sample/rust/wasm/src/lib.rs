// Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>. All rights reserved.
// Proprietary: see the LICENSE file at the root of this repository.
//! The browser file: the functions of `rust_sample` behind ABI 1. The table is append-only: a function keeps its number.

use drishti_wasm_abi::{dr_export, Function, Item, Out, Refusal, Type, STATUS_DOMAIN, STATUS_NOT_UNDERSTOOD, STATUS_OUT_OF_MEMORY};
use rust_sample::Error;

fn refusal(e: Error) -> Refusal {
    match e {
        Error::Domain(message) => Refusal {
            status: STATUS_DOMAIN,
            message,
        },
        Error::OutOfMemory => Refusal {
            status: STATUS_OUT_OF_MEMORY,
            message: "no memory for the answer".into(),
        },
    }
}

/// The ABI crate checks the types against the table before a function runs, so this is a defect of the table.
fn not_understood() -> Refusal {
    Refusal {
        status: STATUS_NOT_UNDERSTOOD,
        message: "the arguments do not match the function".into(),
    }
}

fn tail_stats(items: &[Item<'_>]) -> Result<Vec<Out>, Refusal> {
    let [Item::F64 { values, validity }, Item::Number(level)] = *items else {
        return Err(not_understood());
    };
    let a = rust_sample::tail_stats(values, validity, level).map_err(refusal)?;
    Ok(vec![Out::Number(a.loss), Out::F64(a.tail)])
}

fn group_sum(items: &[Item<'_>]) -> Result<Vec<Out>, Refusal> {
    let [Item::U32 {
        values: keys,
        validity: kv,
    }, Item::Integer(groups), Item::F64 { values, validity: vv }] = *items
    else {
        return Err(not_understood());
    };
    let a = rust_sample::group_sum(keys, kv, groups, values, vv).map_err(refusal)?;
    Ok(vec![Out::F64(a.sums), Out::I64(a.counts)])
}

/// The function table.
pub static TABLE: [Function; 2] = [
    Function {
        name: "tail_stats",
        ins: &[("pnl", Type::F64), ("level", Type::Number)],
        outs: &[("loss", Type::Number), ("tail", Type::F64)],
        run: tail_stats,
    },
    Function {
        name: "group_sum",
        ins: &[("keys", Type::U32), ("groups", Type::Integer), ("values", Type::F64)],
        outs: &[("sums", Type::F64), ("counts", Type::I64)],
        run: group_sum,
    },
];

/// The `drishti.abi` section: equal to `abi_json("rust_sample", version, &TABLE)` (a native test checks it).
pub const ABI_JSON: &str = concat!(
    r#"{"abi":1,"crate":"rust_sample","version":""#,
    env!("CARGO_PKG_VERSION"),
    r#"","functions":["#,
    r#"{"name":"tail_stats","in":[{"name":"pnl","type":"f64[]"},{"name":"level","type":"number"}],"#,
    r#""out":[{"name":"loss","type":"number"},{"name":"tail","type":"f64[]"}]},"#,
    r#"{"name":"group_sum","in":[{"name":"keys","type":"u32[]"},{"name":"groups","type":"integer"},{"name":"values","type":"f64[]"}],"#,
    r#""out":[{"name":"sums","type":"f64[]"},{"name":"counts","type":"i64[]"}]}]}"#,
);

dr_export!(TABLE, ABI_JSON);

#[cfg(test)]
mod tests {
    use super::*;
    use drishti_wasm_abi::host::{Bump, Response, Value};
    use drishti_wasm_abi::{abi_json, STATUS_OK};

    fn call(f: u32, args: &[Value]) -> Response {
        let mut memory = Bump::new(1 << 16);
        let (req, len) = memory.request(args);
        memory.call_read(&TABLE, f, req, len)
    }

    #[test]
    fn the_section_names_the_table() {
        assert_eq!(ABI_JSON, abi_json("rust_sample", env!("CARGO_PKG_VERSION"), &TABLE));
    }

    #[test]
    fn both_functions_answer_through_their_blocks() {
        let r = call(0, &[Value::F64(vec![3.0, -5.0, 1.0, -2.0], None), Value::Number(0.5)]);
        assert_eq!(r.status, STATUS_OK, "{}", r.message);
        assert_eq!(r.items, vec![Value::Number(2.0), Value::F64(vec![-5.0, -2.0], None)]);
        let r = call(
            1,
            &[
                Value::U32(vec![1, 0, 1], None),
                Value::Integer(2),
                Value::F64(vec![10.0, 20.0, 30.0], Some(vec![0b011])),
            ],
        );
        assert_eq!(r.status, STATUS_OK, "{}", r.message);
        assert_eq!(r.items, vec![Value::F64(vec![20.0, 10.0], None), Value::I64(vec![1, 1], None)]);
    }

    #[test]
    fn a_refusal_is_status_4_in_words() {
        let r = call(0, &[Value::F64(vec![1.0], None), Value::Number(1.0)]);
        assert_eq!((r.status, r.message.as_str()), (STATUS_DOMAIN, "level must be above 0 and below 1"));
    }
}
