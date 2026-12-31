---
module: large_exposures_py
title: Large exposures
domain: large_exposures_py
version: 0.1.3
summary: "Large exposures under OSFI Guideline B-2: each counterparty and group of connected counterparties after credit risk mitigation against Tier 1, the 10 % threshold, the 25 % limit (tighter between systemically important banks), exemptions, the largest 20 and an OSFI930-shaped export; written entirely in Python"
---
<!--
  Project Drishti · Any data. Any domain. One grammar.

  Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
  All rights reserved.

  PROPRIETARY AND CONFIDENTIAL.

  See the LICENSE file in the root of this repository for the full terms.
-->
# Large exposures (`large_exposures_py`)

Concentration under OSFI Guideline B-2, Large Exposure Limits. The module measures the bank's exposure to each counterparty and each group of
connected counterparties against Tier 1 capital:

```
share of Tier 1 = (gross exposure + as a CRM provider − credit risk mitigation) / Tier 1
large at ≥ 10 %;   breach above 25 %  (20 % or 15 % between systemically important banks)
```

It covers:

- **groups of connected counterparties** by control (more than 50 % of the voting rights, or another control indicator) and economic
  interdependence (50 % or more of receipts, or another dependence indicator). The reason each member is in its group is kept and shown, and
  nothing is grouped through an exempt sovereign;
- **the exposure measure:**
  - on-balance;
  - off-balance with its CCF (at least 10 %);
  - derivatives at their SA-CCR EAD, from the SA-CCR engine when that module is installed, else the EAD supplied, with the step saying which;
  - securities financing;
  - trading, structures and central counterparties;
- **credit risk mitigation by substitution:**
  - eligible collateral, guarantees, credit derivatives and netting, at most the exposure;
  - maturity mismatches;
  - the provider takes on the exposure;
- **exemptions** (B-2 ¶14: the Government of Canada, provinces, 0 % sovereigns, intraday interbank, qualifying CCP clearing …), labelled and
  reported, never hidden;
- **Tier 1 per date**: the 10 % threshold, the 25 % limit and the tighter limits of ¶7, and each breach with the amount over;
- **the lists**: every exposure at or above 10 %, the largest N (20 by default as OSFI requires, a setting up to 500), the groups, and an
  OSFI930-shaped export (CSV and XLSX laid out like the return's two worksheets, for the bank's own review: nothing is filed).

The module is written entirely in Python, with no Java. Its engine `large-exposures` runs on the engine host through the Python worker shell.
The module id is `large_exposures_py` and the Python package is `large_exposures`. Nothing is valued here: the exposures, the collateral after
haircuts, the look-through and the offsetting are supplied by the bank.

> **Version `0.1.3`.** Built and included:
>
> - the maths (standard library only) and the parameter file, with a B-2 paragraph on every value;
> - the engine with five outputs;
> - the four kinds with contracts and Sutras;
> - the page (Overview, Group, Playground, Files);
> - the OSFI930-shaped CSV and XLSX;
> - the seeded sample data, the command line, and the guide, data guide and tutorial.

## What it computes

| Engine | Kind it writes | Reads | Method |
|---|---|---|---|
| `LargeExposures` (`large-exposures`) | `large-exposures` | `le-counterparties`, `le-exposures`, `le-capital`; `saccr-ead` when the SA-CCR module is installed | groups (B-2 ¶63-71), exposure measure (¶16-17), mitigation and substitution (¶18-25), exemptions (¶14-15), share of Tier 1, threshold, limit and rank (¶2-8) |

The engine's other outputs are:

- `le-explain`: one group or counterparty step by step;
- `le-osfi930`: the return's two worksheets;
- `le-playground` and `le-demo-book`: the Playground.

`docs/GUIDE.md` gives every step with its formula, parameter and paragraph. Its worked examples cover a group, mitigation and an exemption.

## Data structures

The site supplies three input kinds; the engine writes one. `docs/DATA_GUIDE.md` gives every field with its type, unit and validation, and the
refusal code of each problem (`LEX-D01` to `LEX-D21`).

| Kind | Word | Key | Grain | Main fields |
|---|---|---|---|---|
| `le-counterparties` | `LECP` | `COUNTERPARTY_ID` | one counterparty a date | `NAME`, `LEI`, `PARENT_ID`, `VOTING_SHARE`, `CONTROL_INDICATOR`, `REVENUE_SHARE`, `DEPENDENCE_INDICATOR`, `SIB_STATUS`, `EXEMPT_CODE`, `INDUSTRY_SYSTEM`, `INDUSTRY_CODE` |
| `le-exposures` | `LEEX` | `EXPOSURE_ID` | one exposure a date | `COUNTERPARTY_ID`, `EXPOSURE_TYPE`, `AMOUNT`, `CCF_CATEGORY`, `NETTING_SET_ID`, `EAD_SUPPLIED`, `CRM_TYPE`, `CRM_AMOUNT`, `CRM_PROVIDER_ID`, `CRM_ELIGIBLE`, the maturities, `EXEMPT_CODE` |
| `le-capital` | `LET1` | `CAPITAL_ID` | one row a date | `TIER1`, `INSTITUTION_TYPE` (DSIB or GSIB) |
| `large-exposures` | `LEX` | `ROW_ID` | TOTAL, ENTITY and MEMBER rows a date | the OSFI930 columns, `GROSS`, `NET`, `EXEMPT_TOTAL`, `SHARE_OF_TIER1`, `LIMIT`, `LARGE`, `BREACH`, `OVER_AMOUNT`, `RANK`, `IN_LARGEST`, `LINK_REASON`, `LINK_TEST` |

Amounts are in the reporting currency; shares are fractions of Tier 1. The BI table `large_exposures`, with the pivot preset `LEXB`, reads
the output.

## The page

`LEXP` (menu Large exposures, route `/m/large_exposures_py/concentration`) opens the page. It is built for a phone first and has four tabs:

- **Overview:** the switches Largest 20 / ≥ 10 % of Tier 1 / OSFI930 file; tiles for Tier 1, the count at or above 10 % and the breaches; bars
  of the share of Tier 1 after mitigation, with lines at 10 % and the limit, a breach labelled "Over 25 % limit" and an exempt one "Exempt".
- **Group:** the share of Tier 1 and the amount over the limit; gross exposure → mitigation → exposure after mitigation, each with its
  formula; the members with why each is grouped; "Why grouped" in words with the B-2 test.
- **Playground:** Tier 1, up to 50 counterparties and 50 exposures, computed again on the server, with two what-if parameters.
- **Files:** the records with their CSV, JSON Lines and PDF.

`docs/TUTORIAL.md` walks through it with the UI, the command line and the YAML at each step.

## Install

The module ships as one package, `large_exposures_py-0.1.3.dmod`. The package holds the Python package, the engine's descriptor and settings,
the contracts, the Sutras, the page and the sample data. It needs no Java, no pom and no Maven step, and nothing goes into `lib/engines`.

1. **Make the package** from a Drishti install or checkout, with the modules repository beside it:
   `java -jar lib/drishti-server-*-exec.jar module pack <drishti-modules>/modules/large_exposures_py --out dist`
2. **Check it.** `java -jar lib/drishti-server-*-exec.jar module verify dist/large_exposures_py-0.1.3.dmod --conformance` runs the module
   rules (C1 to C18).
3. **Install it** with `java -jar lib/drishti-server-*-exec.jar module install dist --into <modules folder>`, then restart the server. On an
   application, also add `large_exposures_py` to the distribution's `modules:`.
4. **Switch it on.** An administrator switches the module on under Admin, Modules. While it is off, its page, kinds and engine are not served.
   Install and switch on `sa_ccr_py` as well if derivatives should take the SA-CCR engine's EAD.
5. **Load the sample data** (optional) into the module's lake, by default `<data folder>/delta/large_exposures_py`. The module's command group
   is found through the modules folder, named with the settings:
   ```
   printf "drishti.home=$PWD\n" > modules-here.ini
   DRISHTI_MODULES_HOME=<drishti-modules>/modules python tools/drishti.py --settings modules-here.ini large_exposures_py verify
   DRISHTI_MODULES_HOME=<drishti-modules>/modules python tools/drishti.py --settings modules-here.ini large_exposures_py build --lake <data folder>/delta/large_exposures_py
   ```
   `DRISHTI_MODULES_HOME` names the folder that holds the modules (`<drishti-modules>/modules`, not the repository root). A folder outside the
   Drishti checkout is read only when `--settings` names a settings file. Your own data goes in the same three input kinds (the data guide).

**Reading inputs.** The engines read their inputs through the worker SDK's `inputs.columns(..)`, the one reader of the platform.

**Pins and certificate.**

- The module needs a server whose kernel API is 1.2 or later and below 2 (`kernel: ">=1.2 <2.0"` in `module.yaml`).
- It is built against the SDK named in `sdk.pin`.
- The server hosts the engine the package names, checked against the digest of its Python code.
- `java -jar lib/drishti-server-*-exec.jar module kit dist/large_exposures_py-0.1.3.dmod --cases modules/large_exposures_py/tests/kit` runs
  the engine kit (the hand-worked day and Playground suites) on the package over a real worker. A site that requires certified engines keeps
  that run's certificate beside the package.

**Settings.** The engine's settings are in `engines/large-exposures.yaml`; a site's `config/engines/large-exposures.yaml` sits above them. A
request's `largest` sets the list's length (default 20). `parameters-file` names another parameter file in the same form as
`python/large_exposures/le-parameters.yaml`.

## Access rules

The engine reads its inputs as the person who asks, so row rules and column masks hold on every way out:

- the page;
- the JSON API;
- the CSV, JSON Lines and PDF files;
- the explanation handed to Ask.

A role whose rule shows some counterparties sees their rows only. A record of another counterparty is answered as one that does not exist. A
role that may not open `large-exposures` is refused. The module's server test (`tests/test_large_exposures_py_server.py`) proves each cell of
the access grid for large exposures (`large-exposures.*` in Banking's `tests/access/access_grid.tsv`).

## Role

The pack ships one role, `le-analyst`: the module's four record kinds, and the right to write a note on a counterparty's connection
once `edit.enabled` is set. The note waits for another person's approval; the role cannot approve. Give it beside a person's other roles.

## COMMANDS

<!-- commands:begin (generated from functions.yaml by tools/functions_doc.py; do not edit by hand) -->

| Surface | What |
|---|---|
| Command-bar words | `LEXP`, `LECP`, `LEEX`, `LET1`, `LEX` |
| Pivot words | `LEXB` |
| CLI group | `python tools/drishti.py large_exposures_py <command>`: `kinds`, `lookup`, `build`, `verify` |
| API | `POST /m/large_exposures_py/api/large-exposures/output` |
| API | `GET /m/large_exposures_py/api/large-exposures/outputs/{output}` |
| Engines | `LargeExposures` |

| Engine | Word | Kind it writes | Reads | What it does | Worked example |
|---|---|---|---|---|---|
| `LargeExposures` | `LEX` | `large-exposures` | `le-counterparties`, `le-exposures`, `le-capital` | Large exposures under OSFI Guideline B-2: each counterparty and group of connected counterparties after credit risk mitigation, against Tier 1, its threshold and its limit. | `LargeExposures('Alder group, Tier 1 1,000,000,000: gross 352,000,000, mitigation 81,666,667; share of Tier 1 after mitigation') = 0.27033333` |

<!-- commands:end -->

Examples for each are in [docs/GUIDE.md](docs/GUIDE.md). Without a server, run from `modules/large_exposures_py/python`:
`python -m large_exposures kinds|run|explain|osfi930|playground`.

## Dependencies

- **Framework:** the pinned SDK (`sdk.pin`), the delta connector, Elements, and the engine host with the Python worker shell.
- **Optional module:** `sa_ccr_py` (`>=0.1 <1`). When it is installed, derivatives take its engine's EAD by netting set. Without it they take
  the EAD supplied, and the step says so.
- **Python libraries:** the standard library. The parameter file is read with PyYAML and the tables with pyarrow, which the worker already has.
  The XLSX is written with the standard library.

## Data sources

The parameters come from OSFI Guideline B-2, Large Exposure Limits, a public guideline, and each is cited by paragraph. The CCFs come from OSFI
CAR Chapter 3. The export follows the OSFI930 Large Exposures Return instructions.

The committed test data is synthetic (`tools/generate_data.py`, seed 13): 300 counterparties, about 45 of them in groups, and about 2,400
exposures at each of two quarter ends, 2026-06-30 and 2026-09-30. On 2026-09-30, five entities are at or above 10 % of Tier 1. One group is
over its limit, one province is exempt, and one G-SIB counts against the tighter 20 % limit.

## Known limitations

- The look-through of funds and securitisations, and trading book offsetting, are the bank's; those exposures are taken as supplied.
- Collateral is supplied after haircuts. The module checks its maturity but not its eligibility; `CRM_ELIGIBLE` is the bank's word.
- Groups come from the connections the bank supplies. The module applies B-2's tests to them but does not discover connections.
- The OSFI930-shaped file is for review: it is not the return, and nothing is filed.
- The Playground holds at most 50 counterparties and 50 exposures.
- A row rule that hides a group's parent or a guarantee's provider from a role makes the group or the substitution unknown to it: the engine
  refuses that entity in words (`LEX-D06`, `LEX-D12`) rather than answer with part of the group.
- Each input table must hold every column of its kind. An optional column may be empty on a row (see the data guide).

## Documents

- [docs/GUIDE.md](docs/GUIDE.md): the method step by step, the worked examples, the lists, the page and the engine.
- [docs/DATA_GUIDE.md](docs/DATA_GUIDE.md): every field and refusal code.
- [docs/TUTORIAL.md](docs/TUTORIAL.md): step by step with the UI, the command line and the YAML.

## Changes

| Version | What changed |
|---|---|
| 0.1.3 | The module ships its own role, `le-analyst`; sample applications for generated screens and a connection note saved through a declared action; the large-exposures table declares its three key columns; the menu entry of the large-exposures records has its own label. Menu entries and cards open the latest or first record of their kind instead of a fixed sample record. A release holds the sample data for its last 10 business days. The module declares an acceptance proof for every kind it provides (`drishti.py doctor --acceptance`). The tutorial carries its Help details: track, minutes, level and what it needs. |
| 0.1.2 | The links of `PARENT_ID`, `COUNTERPARTY_ID` and `CRM_PROVIDER_ID` are this pack's own (`scope: pack`), so the module stands beside one that links a field of the same name to its own kind. |
| 0.1.1 | The Home opens from the module menu and the landing links: its watch-list area is named `watch`, no longer the status row the page draws itself, which made the Home refuse to open. The command line works when the module is installed as a package (`build` and `verify` read its data out of the `.dmod` and stop with an error when no data file is found), `build` passes the `--settings` it was given on to the loader, lays each table out as the pack declares (promoted columns) and stops on the loader's first non-zero exit code. |
| 0.1.0 | First version. Covers groups of connected counterparties with the reason for each member, the B-2 exposure measure with SA-CCR derivatives, mitigation by substitution, labelled exemptions, the 10 % threshold, the 25 % limit and the tighter limits between systemically important banks, and the largest-N list as a setting. Includes the OSFI930-shaped CSV and XLSX, the page (Overview, Group, Playground, Files), the engine `large-exposures` with no Java, the command line and the sample data. |
