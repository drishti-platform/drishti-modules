---
title: Browser kernels in Rust (WebAssembly)
audience: module developers who need a compute kernel
summary: "Browser kernels in Rust (WebAssembly): chapter 16 of the Module Developer's Guide"
---

<!--
  Project Drishti · Any data. Any domain. One grammar.

  Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
  All rights reserved.

  PROPRIETARY AND CONFIDENTIAL.

  See the LICENSE file in the root of this repository for the full terms.
-->

Guide › 16 Browser kernels in Rust (WebAssembly) · [‹ previous](15-performance.md) · [contents](README.md) · [next ›](17-ide-setup.md)

# Browser kernels in Rust (WebAssembly)

A module's compute runs on the server, in Java or Python engines ([chapter 4](04-python-engines.md), [chapter 7](07-java-modules.md)); its pages display
what the server answers. A module has no Rust build step, no `module.yaml` key for a kernel and no kernel check.

<!--
TODO (browser kernels): write this part only when the Rust sample and the kernel it builds on are merged. Sections, matching the contents page:
"Write a kernel", "The ABI" (ABI 1), "Check a kernel" (byte-equal vectors against the reference), "Packaging and page calls" (only if built).
Then replace the paragraph above.
-->

---
Guide › 16 Browser kernels in Rust (WebAssembly) · [‹ previous](15-performance.md) · [contents](README.md) · [next ›](17-ide-setup.md)
