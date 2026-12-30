<!--
  Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
  All rights reserved. Proprietary: see the LICENSE file at the root of this repository.
-->
# rust_sample

A small browser kernel written in Rust, to copy from. The guide chapter is [A browser kernel in Rust](A_BROWSER_KERNEL_IN_RUST.md).

| Function | Takes | Answers |
|---|---|---|
| `tail_stats` | `pnl` f64[], `level` number | `var` number, `tail` f64[] |
| `group_sum` | `keys` u32[], `groups` integer, `values` f64[] | `sums` f64[], `counts` i64[] |

```
rust/            the workspace: the kernels (src/), their vector tests (tests/), the file crate (wasm/), the ABI crate (vendor/)
vectors/         cases as JSONL: inputs and expected values
```

Test it from `rust/`: `cargo test --offline --locked --workspace`.
