---
title: Rust Module Developer Guide
audience: developers who plan to write a browser kernel in Rust for a Drishti module
summary: "A browser kernel in Rust: a WebAssembly file (ABI 1) that a page runs on columns it holds. The server does not run it."
---
<!--
  Project Drishti · Any data. Any domain. One grammar.

  Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
  All rights reserved.

  PROPRIETARY AND CONFIDENTIAL.

  See the LICENSE file in the root of this repository for the full terms.
-->

# Rust Module Developer Guide: a browser kernel

> **Draft.** The sample kernel and its tests work as written here. Building a module's browser file, packing it and calling it from a
> page are not available yet; sections 6 and 7 describe the design.

The worked example is [examples/rust_sample](../examples/rust_sample/). Everything else of a module (data, contracts, pages, commands)
is as in the [Module Developer Guide](MODULE_DEVELOPER_GUIDE.md). Compute that the server runs is written in
[Python](PYTHON_MODULE_DEVELOPER_GUIDE.md) or [Java](JAVA_MODULE_DEVELOPER_GUIDE.md); there are no native Rust libraries in a module.

A **browser kernel** is a WebAssembly file (ABI 1) that a page runs on columns it already holds. Use it for a hot loop that is too slow in
JavaScript. It runs in the browser only: **the server does not run it**, and a figure it gives is a preview, not an official number.

## 1. What you need

Rust 1.98.1 with the target `wasm32-unknown-unknown`, as `rust-toolchain.toml` pins them. You install both yourself; nothing is
installed or downloaded for you. People who **use** the module install nothing, on Windows too: the file runs in the browser.

## 2. Layout

Paths are relative to the sample's folder.

| Folder | Holds |
|---|---|
| `rust/src` | the kernels: plain functions over slices |
| `rust/wasm` | the function table that puts them behind the ABI |
| `rust/vendor/drishti-wasm-abi` | the ABI crate, copied as it is; do not edit it |
| `rust/tests`, `vectors` | the tests and their cases |

## 3. Write a kernel

Keep the maths apart from the file. A kernel in `rust/src` takes slices and returns owned values or an error in words.

- No `unsafe`, no dependencies, no clock, randomness, threads or I/O.
- No `HashMap` order in a result; sort with `total_cmp`; state the order of every sum.
- Reserve caller-sized memory with `try_reserve_exact`, so that too large a request is a refusal and not a crash.
- A missing value arrives as a bit in a validity bitmap: decide what it means and say so.

`tail_stats` sorts the present values ascending, takes the tail size `t = n (1 - level)` (snapped to a whole number when it is
within rounding of one), sets `k = max(1, ceil t)` and answers `loss = -s[k-1]` with the `k` worst values. That is
the sample's own rule, not Drishti's VaR. `group_sum` adds each
value into the group of its key, in row order.

## 4. Put it behind the ABI

In `rust/wasm/src/lib.rs` give each function a row of `TABLE`: its name, its inputs, its outputs and a short wrapper. Add rows at
the end only, since a function keeps its number. Write the same table as JSON in `ABI_JSON` (a test compares the two), and call
`dr_export!(TABLE, ABI_JSON)`. Text never reaches the file: group names arrive as `u32` codes.

A refusal is an answer: status 4 with up to 200 ASCII bytes of words, status 2 when memory could not be had.

## 5. Check it

Write the cases first, in `vectors/*.jsonl`, with expected values taken from the definition rather than from your code. Then, in
`rust/`:

```
cargo test --offline --locked --workspace
cargo test --offline --locked --workspace --target wasm32-unknown-unknown --no-run
```

The second command compiles the exports, which exist only for the browser target.

## 6. Build, pack and install (not available yet)

The module tool will build the file with fixed compiler flags and a declared memory maximum, refuse a file that imports anything
or uses instructions outside the profile, record its SHA-256, and refuse a committed file that its source does not build. Without
`cargo` it reports "not verified"; a release build fails. `module.yaml` will name the file and the functions a page may call:

```yaml
browser:
  wasm:
    - {file: lib/kernel.wasm, functions: [tail_stats, group_sum]}
rust: {crate: rust, toolchain: "1.98.1"}
```

## 7. Call it from a page (not available yet)

```js
const answer = await an.call(table, 'rust_sample.tail_stats', args);
```

The named columns are copied into a fresh instance of the file for that one call, and the instance is dropped after the answer.
The file never sees the table's memory.
