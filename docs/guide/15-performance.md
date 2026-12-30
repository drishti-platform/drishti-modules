---
title: Performance
audience: module developers
summary: "Performance: chapter 15 of the Module Developer's Guide"
---

<!--
  Project Drishti · Any data. Any domain. One grammar.

  Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
  All rights reserved.

  PROPRIETARY AND CONFIDENTIAL.

  See the LICENSE file in the root of this repository for the full terms.
-->

Guide › 15 Performance · [‹ previous](14-packaging-release.md) · [contents](README.md) · [next ›](16-browser-kernels.md)

# Performance

Measure first. Most modules are fast enough with plain code over the platform's columns; the rules below keep them that way at volume.

## Zero-copy views

Bulk data exists once, in memory the host owns, and engines read it in place (SPEC section 18 of the
[engine API specification](https://github.com/drishti-platform/drishti-api/blob/main/spec/1/SPEC.md)).

- Ask `inputs.table(name).columns(...)` for the columns you use: numbers arrive as double and long buffers, text as dictionary codes, vectors as
  fixed-width rows.
- A view is valid only while its lease is open. Do not keep it past the call, and do not copy a column to keep it.
- Declare in the descriptor only the columns you read: nothing else is delivered.
- Hand a large result on as a mapped file instead of building it again (`FrameResult.mapped()`, `TableWriter`).

[Drishti Math](https://github.com/drishti-platform/drishti-math/blob/main/docs/MEMORY.md) provides the views, the sums and the frame engine that work on
these buffers; an engine reaches its frame engine through `context.frames()`.

## Mapped inputs

A Python engine normally receives the caller's rows as a file written for it. With the descriptor option `worker-inputs: mapped` it asks for the
data as the host already holds it:

```yaml
options:
  worker-inputs: mapped      # default: files
```

The host answers with its own file when it can prove that changes nothing: one kind, each date held as a file (hot memory), and the caller sees
every row and every field of it. Otherwise it writes the caller's rows as before, so the engine never needs to know which happened
([chapter 4](04-python-engines.md)).

## Minimal heap and production heap

Use as little heap as possible. What can be mapped is mapped, shared and held once; the heap holds no copy of it.

- Reserve from the memory budget before taking more than 1 MB (`context.memory().reserve`), release at `close`, and size nothing from
  `Runtime.maxMemory()`.
- Report `memoryBytes()` truthfully and give warm state back in `trim`.
- State `limits.memory` in the descriptor and, for a Java module, `resources: {memory-mb: ...}` in `module.yaml`.

The development default is a 2 GB heap; plan production with 32 GB and check your limits and defaults against it, not only against a laptop.
The budget, the shares and the Admin → Caches page are described in
[Memory and state](https://github.com/drishti-platform/drishti/blob/main/docs/architecture/MEMORY_AND_STATE.md).

| Way | What to do |
|---|---|
| UI | Admin → Caches and Admin → Health show each engine's memory and mapped bytes |
| CLI | `python tools/drishti.py server engines show <id>` |
| YAML | `limits:` in the descriptor; `limits.memory-mb` or `memory-share` in `engines/<id>.yaml` |

## Hybrid memory: resident, mapped and cold

The newest business dates of a configured target are kept ready, one file per date:

| Tier | Which dates (shipped) | Cost |
|---|---|---|
| Resident | the newest 5 | mapped, touched in advance |
| Mapped | the next, up to 15 | mapped, the operating system keeps or drops pages |
| Cold | everything else | read from the lake |

A tier is a state of one file, so moving between them copies nothing. **Cold is always correct**: a failed build serves the date from the lake and
shows in health. Your engine asks for its inputs the same way whatever the tier. Operators tune it with the settings `drishti.hot.target.<name>.*`
([chapter 10](10-settings.md)); it applies to any module's kinds.

## Arrow

Tables travel as Arrow: between the server and Python workers as Arrow files that are mapped, not parsed, and out to clients over Arrow Flight.

- In Python, work on the columns (`pyarrow`, NumPy or Polars as declared in the module's requirements), not on rows of dictionaries.
- A Python result of a pack function is one Arrow file; keep batches within 65,536 rows.
- Native threads are capped in the worker; do not start your own.

## When to use Java rather than Python

| Choose Python when | Choose Java when |
|---|---|
| the maths reads naturally in NumPy, pandas or Polars | a loop runs over millions of values on every request |
| the logic changes often and needs no build step | you need incremental changes, partitions or a formula workbook over large data |
| a failure must be contained: a worker that dies is restarted | the figure must be computed next to the server's memory with no file hand-off |

A Python worker is a separate process, one call at a time per worker, scaled by the size of the pool; a Java engine uses the server's threads.
Either way the figures are computed on the server; pages only display them. Separate-process modules of other kinds are planned.

---
Guide › 15 Performance · [‹ previous](14-packaging-release.md) · [contents](README.md) · [next ›](16-browser-kernels.md)
