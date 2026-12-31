<!--
  Project Drishti · Any data. Any domain. One grammar.

  Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
  All rights reserved.

  PROPRIETARY AND CONFIDENTIAL.

  See the LICENSE file in the root of this repository for the full terms.
-->
# sa_ccr_py: data guide

The SA-CCR module computes the exposure at default (EAD) of every netting set under OSFI CAR Chapter 7, section 7.1.7, with the Basel
Framework CRE52 as reference. It reads two **supplied** kinds, the trades and the netting sets' margin terms, and writes one **computed** kind, the
EAD. It also reads the bank's own SA-CCR figures when a site supplies them (`sa-ccr`), to set them beside its own. Drishti never prices:
the mark-to-market, the option inputs and the collateral are the bank's. General rules (JSONL, then Delta, then
connector; `business_date`; as-of; contract attributes) are in `docs/DATA_CONVENTIONS.md` of the drishti-modules repository.

**Domain folder:** `sa_ccr_py`. **Lake tables:** `sa_ccr_py.saccr-trades`, `sa_ccr_py.saccr-netting-sets`, `sa_ccr_py.saccr-ead`, and
`credit.sa-ccr` of the lake `demo` for the supplied figures (that table keeps its folder, `<data folder>/delta/demo/credit/sa-ccr`).
Presence: R required, O optional. System columns on every table: `business_date`, `source` and `loaded_at`. Times are in **years from the
business date** (convert a trade's dates before loading: days / 365). Amounts are in the netting set's reporting currency.

Every column of a kind must be in its table, even when it is optional. An optional column may be empty on a row, but the table must hold it.
The engine asks for the columns it reads, and a table that lacks one is answered as not found, naming the column (for example
`missing columns: SHIFT`). When loading from JSONL, write an optional field on at least one row of the day (an option's `SHIFT` of `0.0`
does this), or add the column to the table.

## saccr-netting-sets (key NETTING_SET_ID; id `NS-`; one row per netting set and business date)

| Column | Type | Presence | Meaning |
|---|---|---|---|
| NETTING_SET_ID | id | R | the netting set (`^NS-`), as the legal netting agreement names it |
| COUNTERPARTY_ID | id | R | its counterparty |
| MARGINED | flag | R | `true` when a variation margin agreement covers the set (para 112-114, 143) |
| CLEARED | flag | O | `true` for a set cleared through a central counterparty: the MPOR floor is 5 days (para 141) |
| THRESHOLD | amount | O | TH, the positive exposure below which the counterparty posts no variation margin (0 when not margined) |
| MTA | amount | O | the minimum transfer amount of the margin agreement |
| NICA | amount | O | the net independent collateral amount: held minus posted, after haircuts; negative when the bank has posted more (para 112) |
| VM_HELD | amount | O | the variation margin held, net of the margin posted, after haircuts (negative when posted) |
| MPOR_DAYS | amount | O | the margin period of risk the agreement implies, in business days; the floors of para 141-142 apply under it (0: the floor) |
| MARGIN_FREQUENCY_DAYS | amount | O | F, the remargining period in business days (1 for daily); the MPOR is max(floor, MPOR_DAYS) + F − 1 |
| DISPUTES | integer | O | margin call disputes in the previous two quarters that lasted longer than the MPOR: more than 2 doubles the floor (para 142) |
| ILLIQUID_COLLATERAL | flag | O | `true` when the set holds illiquid collateral or a hard-to-replace OTC derivative: floor 20 days (para 141) |
| REPORTING_CCY | code | O | the currency of the amounts |

## saccr-trades (key TRADE_ID; id `TRD-`; one row per trade and business date)

| Column | Type | Presence | Meaning |
|---|---|---|---|
| TRADE_ID | id | R | the trade (`^TRD-` in the shipped sample; a site's own ids are kept as they are) |
| NETTING_SET_ID | id | R | the netting set the trade belongs to; its terms must be in `saccr-netting-sets` the same day |
| COUNTERPARTY_ID | id | O | the counterparty (the netting set's; kept here for row rules and lookups) |
| ASSET_CLASS | code | R | `IR`, `FX`, `CREDIT`, `EQUITY` or `COMMODITY`: the primary risk driver (para 124-126) |
| HEDGING_SET | code | O | IR: the currency (`USD`); FX: the pair (`EURUSD`); COMMODITY: `ENERGY`, `METALS`, `AGRICULTURAL` or `OTHER`; BASIS and VOLATILITY trades: the pair or factor of their own set; credit and equity: blank (one set each) |
| SUBCLASS | code | O | CREDIT single name: the rating `AAA` to `CCC`; CREDIT index: `IG` or `SG`; COMMODITY: `ELECTRICITY`, `OIL_GAS`, `METALS`, `AGRICULTURAL` or `OTHER` |
| REFERENCE | text | O | CREDIT and EQUITY: the entity or index; COMMODITY: the commodity type (trades of one type offset fully, para 160) |
| IS_INDEX | flag | O | `true` for an index (credit or equity): its own factor and correlation |
| TRANSACTION_TYPE | code | O | `LINEAR` (default), `OPTION`, `CDO_TRANCHE`, `BASIS` (factor ½, para 137) or `VOLATILITY` (factor 5, para 138) |
| DIRECTION | code | O | `LONG` (default) or `SHORT` in the primary risk factor (para 133); for credit, protection bought is `LONG` (it gains when the spread widens) |
| NOTIONAL | amount | R | IR and credit: the notional; FX: the foreign leg in the reporting currency; equity and commodity: units × price (para 127-129) |
| START_YEARS | amount | O | S, years to the start of the period referenced (IR and credit; 0 when it has started) |
| END_YEARS | amount | O | E, years to the end of the period referenced (IR and credit: required) |
| MATURITY_YEARS | amount | R | M, the latest date the contract may still be active, in years (above 0) |
| EXERCISE_YEARS | amount | O | T, the latest exercise date of an option, in years |
| OPTION_TYPE | code | O | `CALL` or `PUT` (options) |
| BOUGHT_SOLD | code | O | `BOUGHT` or `SOLD` (options) |
| STRIKE | amount | O | K, the option's strike (a rate for a swaption) |
| UNDERLYING_PRICE | amount | O | P, the underlying's price (a forward rate for a swaption) |
| SHIFT | amount | O | λ, the shift for negative rates or prices (para 134; 0 by default) |
| ATTACHMENT | amount | O | A, a CDO tranche's attachment point (0 to 1) |
| DETACHMENT | amount | O | D, its detachment point (above A, at most 1) |
| MTM | amount | R | the trade's mark-to-market, signed, from the bank's valuation |
| REPORTING_CCY | code | O | the currency of the amounts |

## saccr-ead (key ROW_ID; id `SACCR-` and a digit; one row per total, counterparty, netting set, asset class and hedging set)

| Column | Type | Presence | Meaning |
|---|---|---|---|
| ROW_ID | id | R | `SACCR-` + date + level + the names it is for (`^SACCR-`) |
| LEVEL | code | R | `TOTAL`, `COUNTERPARTY`, `NETTING_SET`, `ASSET_CLASS` or `HEDGING_SET` |
| COUNTERPARTY_ID | id | O | the counterparty (not on `TOTAL`) |
| NETTING_SET_ID | id | O | the netting set (on `NETTING_SET` and below) |
| MARGINED | flag | O | whether the netting set is margined |
| ASSET_CLASS | code | O | on `ASSET_CLASS` and `HEDGING_SET` rows; an `ASSET_CLASS` row without a netting set sums the class's add-on over every netting set (before each set's multiplier) |
| HEDGING_SET | code | O | on `HEDGING_SET` rows |
| THRESHOLD | amount | O | the netting set's threshold TH (margined sets, on `NETTING_SET` rows) |
| MTA | amount | O | its minimum transfer amount (margined sets) |
| NICA | amount | O | its net independent collateral amount |
| V | amount | O | the sum of the trades' MTM (para 98) |
| C | amount | O | the collateral: VM held + NICA |
| RC | amount | O | the replacement cost (para 105, 113); summed on `COUNTERPARTY` and `TOTAL` |
| EFFECTIVE_NOTIONAL | amount | O | the hedging set's effective notional (IR: across the maturity buckets; others: the sum of the entities' or types' D) |
| ADDON | amount | O | the add-on of the row's level: hedging set, asset class, or the set's aggregate (para 119) |
| MULTIPLIER | amount | O | the PFE multiplier (para 117-118) |
| PFE | amount | O | multiplier × aggregate add-on |
| EAD | amount | O | α × (RC + PFE), for a margined set at most its unmargined EAD; summed on `COUNTERPARTY` and `TOTAL` |
| EAD_UNMARGINED | amount | O | the EAD the set would have without its margin agreement |
| CAPPED | flag | O | `true` when a margined set's EAD is its unmargined EAD |
| MPOR | amount | O | the margin period of risk used, in business days (margined sets) |
| NETTING_SETS | integer | O | how many netting sets the row covers |
| TRADES | integer | O | how many trades the row covers |
| PARAMS_VERSION | integer | R | the version of `saccr-parameters.yaml` the figures used |

## sa-ccr (key CALC_ID; id `SACCR-` and a letter; one row per netting set's calculation and business date)

The bank's own SA-CCR figures, computed by another engine and supplied: the module reads them and never recomputes them. Their table is
`credit.sa-ccr` of the lake `demo`, where a site has always loaded them (with Banking, before this module owned the kind): they load the same
way, into the same table, and the same records read the same. The word is `CCRSUP`; the SA-CCR page (`SACCR`) of a netting set shows the
supplied figure of that set beside its own, with the difference. The contract (`packs/sa_ccr_py/contracts/sa-ccr.contract.yaml`) is
written by people and kept as it is.

| Column | Type | Presence | Meaning |
|---|---|---|---|
| CALC_ID | id | R | the record's id, `SACCR-` and a letter (`SACCR-NS-0003`); ids with a digit after `SACCR-` are this module's computed rows |
| REPLACEMENT_COST | amount (USD) | R | the loss if the counterparty defaulted today and the trades were replaced, less collateral; never below zero |
| ADD_ON | amount (USD) | R | the aggregate add-on: the potential increase in exposure over the next year, from each asset class's add-on |
| MULTIPLIER | rate | R | the PFE multiplier, between 5 % and 1 |
| EAD | amount (USD) | R | the exposure at default: alpha × (replacement cost + multiplier × add-on) |
| RWA | amount (USD) | R | the risk-weighted assets of the EAD |
| ADD_ONS | record list | R | the add-on of each asset class: `ASSET_CLASS` (`Interest rate`, `Foreign exchange`, `Credit`, `Equity`, `Commodity`) and `ADD_ON` |
| HEDGING_SETS | record list | R | each hedging set: `ASSET_CLASS`, `HEDGING_SET` (a currency), `EFFECTIVE_NOTIONAL` and `SF` (the supervisory factor) |
| NETTING_SET | id | R | the netting set the figures are for (`NS-…`), the same id as in `saccr-netting-sets` |
| ALPHA | rate | R | the alpha used, 1.4 |

A netting set record of another module that names a supplied figure in a field `SACCR` links to it.

Load a site's figures as before, one file per business date, into the lake `demo`:

```
python tools/drishti.py lake build --from sa-ccr.2026-12-18.jsonl.gz --lake demo --domain credit --kind sa-ccr --table sa-ccr --key CALC_ID --as-of 2026-12-18 --mode overwrite-dates
```

The module's sample (twelve netting sets of its own book on 2026-12-18, each figure moved by up to 3 % from the module's own, two left equal)
is in `data/testdata/sa_ccr_py/sa-ccr` and loads into `credit.sa-ccr` with `python tools/drishti.py sa_ccr_py build --lake <data folder>/delta/demo --only sa-ccr`.

## Validation and the codes of refusals

The engine refuses a business date it cannot compute whole, in words naming the trade or netting set, and ends the words with a code. Nothing is
skipped silently and no figure is guessed.

| Code | Problem | Fix |
|---|---|---|
| SACCR-D01 | an option without `CALL`/`PUT` or `BOUGHT`/`SOLD` | fill OPTION_TYPE and BOUGHT_SOLD |
| SACCR-D02 | an option whose P + λ or K + λ is not above 0 | supply the shift λ for negative rates |
| SACCR-D03 | an option without an exercise time T above 0 | fill EXERCISE_YEARS |
| SACCR-D04 | a direction other than `LONG` or `SHORT` | fix DIRECTION |
| SACCR-D05 | a CDO tranche without 0 ≤ A < D ≤ 1 | fix ATTACHMENT and DETACHMENT |
| SACCR-D06 | an unknown transaction type | `LINEAR`, `OPTION`, `CDO_TRANCHE`, `BASIS` or `VOLATILITY` |
| SACCR-D07 | an unknown asset class | `IR`, `FX`, `CREDIT`, `EQUITY` or `COMMODITY` |
| SACCR-D08 | an IR or FX trade without its hedging set | the currency, or the currency pair |
| SACCR-D09 | a commodity hedging set outside the four | `ENERGY`, `METALS`, `AGRICULTURAL`, `OTHER` |
| SACCR-D10 | a credit, equity or commodity trade without its reference | fill REFERENCE |
| SACCR-D11 | a maturity M not above 0 | fill MATURITY_YEARS (matured trades are not loaded) |
| SACCR-D12 | a subclass the supervisory table does not know (a credit rating, a commodity subclass) | see Table 2 in the guide |
| SACCR-D13 | an IR or credit trade without 0 ≤ S ≤ E and E above 0 | fix START_YEARS and END_YEARS |
| SACCR-D14 | a trade handed to the wrong netting set (an internal check) | report it |
| SACCR-D15 | trades whose netting set has no terms row that day | load the set into `saccr-netting-sets` |
| SACCR-D16 | a number column holding text | fix the column named |
| SACCR-D17 | a number that is not finite (NaN, infinity) | fix the column named |
| SACCR-D18 | a terms row without NETTING_SET_ID | fill it |
| SACCR-D19 | a trade without NETTING_SET_ID | fill it |
| SACCR-D20 | the same trade id twice in one Playground book | give each row its own id |
| SACCR-D21 | no netting sets on the business date asked | load the day, or ask a day the lake holds |

A parameter file that is incomplete, cites no paragraph, or holds an unknown entry is refused at the start, in words naming the entry.

## A sample (JSONL, one object a line)

```json
{"NETTING_SET_ID":"NS-0001","business_date":"2026-12-18","COUNTERPARTY_ID":"CP-001","MARGINED":true,"CLEARED":false,"THRESHOLD":0.0,"MTA":250000.0,"NICA":1000000.0,"VM_HELD":-150000.0,"MPOR_DAYS":0.0,"MARGIN_FREQUENCY_DAYS":1.0,"DISPUTES":0,"ILLIQUID_COLLATERAL":false,"REPORTING_CCY":"CAD"}
{"CALC_ID":"SACCR-NS-0003","REPLACEMENT_COST":0,"ADD_ON":224026,"MULTIPLIER":0.7968,"EAD":249916,"RWA":249916,"ADD_ONS":[{"ASSET_CLASS":"Foreign exchange","ADD_ON":224026}],"HEDGING_SETS":[],"NETTING_SET":"NS-0003","ALPHA":1.4,"business_date":"2026-12-18","source":"bank's own SA-CCR engine (synthetic sample)"}
{"TRADE_ID":"TRD-20261218-00001","business_date":"2026-12-18","NETTING_SET_ID":"NS-0001","COUNTERPARTY_ID":"CP-001","ASSET_CLASS":"IR","HEDGING_SET":"USD","TRANSACTION_TYPE":"LINEAR","DIRECTION":"LONG","NOTIONAL":25000000.0,"START_YEARS":0.0,"END_YEARS":7.5,"MATURITY_YEARS":7.5,"MTM":-180000.0,"REPORTING_CCY":"CAD"}
```

The shipped sample (`data/testdata/sa_ccr_py/<kind>/<kind>.<date>.jsonl.gz`) is written by `tools/generate_data.py`: at a release its last 10 business days,
300 netting sets of 120 counterparties and about 3,000 trades a day (the same book, a day older and re-marked each day), every asset class and transaction type, about 40 percent of the sets
margined. The figures are invented. `saccr-ead` in the sample is computed by the module's own engine from the two input kinds.
