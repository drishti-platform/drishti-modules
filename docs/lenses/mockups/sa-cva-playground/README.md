<!--
  Project Drishti · Any data. Any domain. One grammar.

  Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
  All rights reserved.

  PROPRIETARY AND CONFIDENTIAL.

  See the LICENSE file in the root of this repository for the full terms.
-->
# SA-CVA Playground: mock-ups

Three screens for the SA-CVA Playground (the rule: every metric ships a Playground, so a small editable grid of up to 50 rows, the result recomputed live, a step-by-step
explanation with the formula and the actual numbers, and links to the guide). The product owner picks one. Every file is self-contained (system fonts, no CDN); the dark theme
is the default, add `#light` to the address for the light one. Every figure is computed by the module's own maths from one demo book (25 sensitivity rows, 5 netting sets):
SA-CVA 59,698.15 (93,987.46 without the hedges), reduced BA-CVA 124,201.86.

| Option | File | Layout and explanation style |
|---|---|---|
| A (recommended) | [A.html](A.html) · [A.png](A.png) | grid on the left; bucket bars (Sum WS, K_b, the cap), a class waterfall (K_b, root of the sum of squares, gamma, m_CVA) and the class stack on the right |
| B | [B.html](B.html) · [B.png](B.png) | explain ladder WS, K_b, S_b, class capital, total, each step with its formula and numbers inline; grid and parameters in a sticky side column |
| C | [C.html](C.html) · [C.png](C.png) | SA-CVA and reduced BA-CVA side by side on one book: comparison bars, a feature table, each approach with its own inputs and explanation |

All three show the hedge (the R term), the bucket cap S_b where it bites (4 of 9 buckets in the demo book), the cross-bucket gamma, the m_CVA multiplier and an OSFI CAR Chapter 8
paragraph chip on every parameter and step. `build_mockups.py` writes the three pages (`PYTHONPATH=modules/sa_cva_py/python python docs/lenses/mockups/sa-cva-playground/build_mockups.py`); the PNGs are full-page
screenshots at 1600 px width from headless Chromium (Playwright).

**Chosen: A as the Playground page, with B as its Explain tab** (built: `modules/sa_cva_py/console/pages/sa_cva_py_playground.html`, `CVAPLAY`; the BA-CVA of C is the card beside
the hedge). The built screen and its walk-through: `modules/sa_cva_py/docs/GUIDE.md` section 3 and `modules/sa_cva_py/docs/TUTORIAL.md`.

## Build checklist (the screen to build)

| Panel | Contents | Data | Interaction | Phase | Status |
|---|---|---|---|---|---|
| Positions grid | class, type, bucket, factor, name, quality, source (CVA or HEDGE), sensitivity; RW and WS per row; 1 to 50 rows | `cva-sensitivities` shape; RW from `sacva-parameters.yaml` | edit a cell, add, delete, paste from Excel, load from the lake, reset; invalid rows refused in words (MathsError, ParamsError) | build | built |
| Result tiles | SA-CVA, without hedges, buckets capped, m_CVA, BA-CVA | engine result | recompute on edit | build | built |
| Bucket view | Sum WS, K_b without R, what R adds, K_b, S_b, cap flag | `Bucket` of maths.py | pick class and type | build | built |
| Class view | root of sum K_b squared, gamma term, m_CVA, class capital; total of the classes | `ClassCapital`, `SaCvaResult` | click a class | build | built |
| Explain | WS, pair correlations, K_b, S_b, class, total with numbers and OSFI paragraph | `explain.py` (extend to class and total) | pick a bucket | build | built |
| Hedge | R x sum (RW x hedge) squared, K_b with and without it; capital with and without hedge rows | maths.py | toggle hedge rows | build | built |
| Parameters | every value in use with its OSFI paragraph; editable what-if | `Rules`, `sacva-parameters.yaml` | edit a value, reset | build | built |
| BA-CVA (option C) | exposures grid (EAD, M, sector, quality), DF, RW, SCVA, K_reduced, DS; SA/BA ratio | `cva-exposures`, `ba_cva` | edit a cell | build | built |
| Links | guide, tutorial, parameter file; Excel workbook of live formulas | docs | open | build | built |
| Excel workbook | the FRTB-SA and SA-CCR Playground pattern: workbook with live formulas and an Explain tab | maths.py figures as the check | download | later | not drawn |

Edge cases to build for: a CCS bucket 1A and 1B share one bucket; bucket 8 and the other risk classes are not in this release (say so on the page); a correlation matrix that gives a
negative radicand is refused in words; a CCS vega row does not exist (para 46).
