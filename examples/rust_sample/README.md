<!--
  Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
  All rights reserved. Proprietary: see the LICENSE file at the root of this repository.
-->
# rust_sample

A small browser kernel written in Rust, to copy from. Its `loss` shows how a kernel is written; it is not Drishti's VaR. The guide is the [Rust Module Developer Guide](../../docs/RUST_MODULE_DEVELOPER_GUIDE.md).

| Function | Takes | Answers |
|---|---|---|
| `tail_stats` | `pnl` f64[], `level` number | `loss` number, `tail` f64[] |
| `group_sum` | `keys` u32[], `groups` integer, `values` f64[] | `sums` f64[], `counts` i64[] |

```
rust/            the workspace: the kernels (src/), their vector tests (tests/), the file crate (wasm/), the ABI crate (vendor/)
vectors/         cases as JSONL: inputs and expected values
```

Test it from `rust/`: `cargo test --offline --locked --workspace`.

`rust/vendor/drishti-wasm-abi` is a copy of drishti-math's ABI crate at af90ea1, to be replaced when the crate is published
([VENDOR.md](rust/vendor/drishti-wasm-abi/VENDOR.md)).
