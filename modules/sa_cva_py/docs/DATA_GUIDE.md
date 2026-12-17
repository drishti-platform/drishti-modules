<!--
  Project Drishti · Any data. Any domain. One grammar.

  Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
  All rights reserved.

  PROPRIETARY AND CONFIDENTIAL.

  See the LICENSE file in the root of this repository for the full terms.
-->
# sa_cva_py: data guide (SAMPLE)

> **SAMPLE module, version 0.1.0.** It exists to show how a module written in Python is built, tested and shipped, and it is the template `modgen new --from sa_cva_py`
> copies. The capital method follows OSFI CAR 2027 Chapter 8; the parameters are in `packs/sa_cva_py/config/sacva-parameters.yaml`, each with its paragraph. The
> data is synthetic. Nothing here is advice, and a bank's own figures need its own validated sensitivities and exposure model. General rules (JSONL then Delta
> then connector, `business_date`, as-of, contract attributes) are in `docs/DATA_CONVENTIONS.md` of the drishti-modules repository.

**Domain folder:** `sa_cva_py`. **Lake tables:** `sa_cva_py.cva-sensitivities`, `sa_cva_py.cva-exposures`, `sa_cva_py.sacva-capital`, `sa_cva_py.bacva-capital`.
Presence: R required, O optional. System columns on every table: `business_date`, `source` and `loaded_at`. The two input kinds are **supplied** (Drishti
never prices: the sensitivities come from the bank's CVA model, the exposures from its counterparty-credit-risk calculation); the two capital kinds are
**computed** by the module's engines, on the server, from the inputs of one business date.

## cva-sensitivities (key SENS_ID; id `SNS-`; one row per risk factor, netting set and source)

| Column | Type | Presence | Meaning |
|---|---|---|---|
| SENS_ID | id | R | `SNS-` + date + a running number (`^SNS-`) |
| COUNTERPARTY_ID | id | R | the counterparty of the netting set |
| NETTING_SET_ID | id | R | the netting set the sensitivity belongs to |
| RISK_CLASS | code | R | `IR` (interest rate), `FX`, `CCS` (counterparty credit spread) |
| SENS_TYPE | code | R | `DELTA` or `VEGA` (the counterparty credit spread has no vega) |
| BUCKET | code | R | IR and FX: the currency; CCS: the OSFI bucket `1A`, `1B`, `2` to `7` |
| RISK_FACTOR | code | R | IR delta: `1Y`, `2Y`, `5Y`, `10Y`, `30Y`, `INFL` (other currencies: `PARALLEL`, `INFL`); IR vega: `VOL`, `INFL`; FX: `SPOT`, `VOL`; CCS: `0.5Y`, `1Y`, `3Y`, `5Y`, `10Y` |
| SENS_SOURCE | code | R | `CVA` (the change in the portfolio's CVA) or `HEDGE` (the change in the eligible hedges' market value) |
| HEDGE_ID | id | O | the hedge, on a `HEDGE` row |
| SENSITIVITY | amount | R | the supplied change per unit shift of the factor (1 bp for rates and spreads, 1 percent relative for spots and vols), in the reporting currency |
| REPORTING_CCY | code | R | the reporting currency of the amounts |
| REFERENCE_NAME | text | O | CCS: the entity whose spread is shifted (the counterparty, or a hedge's reference name) |
| CREDIT_QUALITY | code | O | CCS: `IG` or `HY_NR` |

## cva-exposures (key EXPOSURE_ID; id `EXP-`; one row per netting set and business date)

| Column | Type | Presence | Meaning |
|---|---|---|---|
| EXPOSURE_ID | id | R | `EXP-` + date + netting set (`^EXP-`) |
| NETTING_SET_ID | id | R | the netting set |
| COUNTERPARTY_ID | id | R | its counterparty |
| SECTOR | code | R | `SOV`, `LOCAL`, `FIN`, `BASIC`, `CONSUMER`, `TECH`, `HEALTH`, `OTHER` (the sector groups of OSFI Table 1) |
| CREDIT_QUALITY | code | R | `IG` or `HY_NR` (high yield and not rated together) |
| EAD | amount | R | the netting set's exposure at default, as computed for counterparty credit risk capital |
| EFFECTIVE_MATURITY | amount | R | the effective maturity in years, without the five-year cap |
| REPORTING_CCY | code | R | the reporting currency of EAD |

## sacva-capital (key ROW_ID; id `SACVA-`; one row per total, risk class, bucket and factor)

| Column | Type | Presence | Meaning |
|---|---|---|---|
| ROW_ID | id | R | `SACVA-` + date + level + the names it is for (`^SACVA-`) |
| LEVEL | code | R | `TOTAL`, `RISK_CLASS`, `BUCKET` or `FACTOR` |
| RISK_CLASS | code | O | the risk class (not on `TOTAL`) |
| SENS_TYPE | code | O | `DELTA` or `VEGA` |
| BUCKET | code | O | the bucket (on `BUCKET` and `FACTOR` rows) |
| RISK_FACTOR | text | O | the factor; CCS: the entity, tenor and quality |
| WS_CVA | amount | O | weighted sensitivity of the CVA (risk weight times the sensitivity), summed on a `BUCKET` row |
| WS_HDG | amount | O | weighted sensitivity of the hedges |
| WS | amount | O | WS_CVA minus WS_HDG (para 53) |
| K_B | amount | O | the bucket's capital K_b (para 54(1)) |
| S_B | amount | O | the bucket's net, capped to minus K_b and K_b (para 54(3)) |
| CAPITAL | amount | O | on `RISK_CLASS`: the class capital K; on `TOTAL`: the sum of the classes |
| PARAMS_VERSION | integer | R | the version of `sacva-parameters.yaml` the figures used |

## bacva-capital (key ROW_ID; id `BACVA-`; the total and one row per counterparty)

| Column | Type | Presence | Meaning |
|---|---|---|---|
| ROW_ID | id | R | `BACVA-` + date + `TOTAL` or `CP-` + counterparty (`^BACVA-`) |
| LEVEL | code | R | `TOTAL` or `COUNTERPARTY` |
| COUNTERPARTY_ID | id | O | on a `COUNTERPARTY` row |
| SCVA | amount | R | the stand-alone CVA (para 16); on `TOTAL`: their sum |
| K_REDUCED | amount | O | on `TOTAL`: the reduced capital before the discount scalar (para 15) |
| CAPITAL | amount | O | on `TOTAL`: DS times K_reduced |
| PARAMS_VERSION | integer | R | the version of `sacva-parameters.yaml` the figures used |
