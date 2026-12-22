<!--
  Project Drishti · Any data. Any domain. One grammar.

  Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
  All rights reserved.

  PROPRIETARY AND CONFIDENTIAL.

  See the LICENSE file in the root of this repository for the full terms.
-->
# SA-CCR: the guide

This guide sets out how the module computes the exposure at default (EAD) of a derivative netting set under the standardised approach for
counterparty credit risk (SA-CCR). The primary source is OSFI's Capital Adequacy Requirements Guideline, Chapter 7, section 7.1.7, cited as
"Ch.7 para n". The Basel Framework, CRE52, is cited beside it as the reference. Each step below gives the formula, the parameter it reads from
`python/sa_ccr/saccr-parameters.yaml` and the paragraph it follows. The worked examples in section 3 are computed by the module itself, so every
figure in them is one the engine gives.

Contents: 1. Look at the figures without a server · 2. The method, step by step · 3. Worked examples per asset class, unmargined and margined ·
4. The parameters · 5. The page · 6. The Playground · 7. The exposure what-if and pre-deal proxy · 8. The engine on the engine host ·
9. Reading from the lake, and who sees what · 10. Known limitations · COMMANDS

## 1. Look at the figures without a server

```
cd modules/sa_ccr_py/python
python -m sa_ccr kinds
python -m sa_ccr ead --day 2026-12-18 --top 5
python -m sa_ccr explain --day 2026-12-18 --netting-set NS-0007
python -m sa_ccr playground
python -m sa_ccr playground --netting-set NS-0007 --day 2026-12-18 --alpha 1.2
python -m sa_ccr proxy --asset-class Rates --notional 10000000 --life-years 5
```

- `ead` prints the day's total EAD, RC and PFE, the add-on of each asset class across the netting sets, and the largest netting sets.
- `explain` prints one netting set step by step. Each step has its formula, the figures put into it and its paragraph.
- `playground` prints what the Playground computes: the demo book, or one netting set of the lake, with any of the three what-if parameters.
- `proxy` prints the SA-CCR scale that the exposure what-if gives one trade (section 7).

All four read the module's own test data. `--data <folder>` names another folder, laid out as `<kind>/<kind>.<date>.jsonl[.gz]`. The code is
the engine's own; nothing is installed and nothing is sent anywhere. A figure that cannot be computed is refused in words with its code
(`refused: … [SACCR-D11]`; the codes are listed in the data guide).

## 2. The method, step by step

A netting set is computed on its own. Its trades are the rows of `saccr-trades` with its `NETTING_SET_ID`, and its terms are its row of
`saccr-netting-sets`. The day's total is the sum over the netting sets. Every sum is taken in a fixed order (`math.fsum`), so the order of the
rows never changes a figure.

<a id="para-98"></a>
### Step 1. Net value V and collateral C (Ch.7 para 98, 105; CRE52.3, CRE52.10)

```
V = Σ MTM of the netting set's trades
C = VM held + NICA      (VM posted is negative; both after haircut)
```

`MTM` is each trade's mark-to-market, supplied. C is the collateral after haircuts, also supplied: the module does not apply the supervisory
haircuts (section 10).

<a id="para-105"></a>
### Step 2a. Replacement cost of an unmargined set (Ch.7 para 105; CRE52.10)

```
RC = max(V − C, 0)
```

<a id="para-112"></a>
### Step 2b. Replacement cost of a margined set (Ch.7 para 112-114; CRE52.18-20)

```
RC = max(V − C, TH + MTA − NICA, 0)
```

TH is the threshold and MTA the minimum transfer amount of the margin agreement. NICA is the net independent collateral amount: the independent
collateral held, minus the unsegregated collateral posted. All three come from the `saccr-netting-sets` row.

<a id="para-124"></a>
### Step 3. Each trade's effective notional (Ch.7 para 124-143; CRE52.30-52)

```
D = δ × d × MF
```

<a id="para-127"></a>
**The adjusted notional d (para 125-127).** For interest rate and credit, d is the notional times the supervisory duration:

```
SD = (exp(−r × S) − exp(−r × E)) / r        r = supervisory_duration_rate = 5%
```

S and E are the start and end of the underlying in years. Both are floored at 10 business days (`time`: 250 business days a year). For FX,
equity and commodity, d is the notional itself: the foreign leg for FX, units times price for equity and commodity, as supplied.

**The supervisory delta δ (para 128-133).**

- A linear trade has δ = +1 when it is long the primary risk factor and −1 when it is short.
- A bought call has δ = +Φ(d1), a sold call −Φ(d1), a bought put −Φ(−d1) and a sold put +Φ(−d1), where
  `d1 = (ln((P + λ) / (K + λ)) + 0.5 σ² T) / (σ √T)`. P is the price or rate, K the strike, T the exercise date, σ the supervisory
  volatility of the subclass, and λ the shift for negative rates (para 134).
- A CDO tranche has `δ = ±15 / ((1 + 14 A) × (1 + 14 D))` (`cdo_delta`): + for protection bought, − for protection sold.

<a id="para-141"></a>
<a id="para-143"></a>
**The maturity factor MF (para 139-143).** An unmargined set has `MF = √(min(M, 1) / 1)`, with M the remaining maturity in years and a floor
of 10 business days. A margined set has `MF = 1.5 × √(MPOR / 250)` for every trade (`margined_maturity_factor`).

The MPOR is `max(floor, the CSA's MPOR) + margin frequency − 1`. The floor (`mpor_floors`) is 10 days, or 5 for a cleared trade. It is 20 days
for a set of more than 5,000 trades or one with illiquid collateral, and it is doubled after more than 2 margin disputes in the last two quarters.

**Basis and volatility trades (para 137-138).** A basis trade forms its own hedging set with `SF × 0.5` (`basis_factor`). A volatility trade
forms its own hedging set with `SF × 5` (`volatility_factor`).

<a id="para-147"></a>
### Step 4a. Interest rate add-on (Ch.7 para 147; CRE52.53-57)

The hedging set is one currency, and its trades fall into three maturity buckets by E: under 1 year, 1 to 5 years, over 5 years
(`ir_maturity_buckets`). The bucket sums D1, D2, D3 are combined as:

```
EN = √(D1² + D2² + D3² + 1.4 D1 D2 + 1.4 D2 D3 + 0.6 D1 D3)     (ir_bucket_correlations)
AddOn(currency) = SF × EN                                         SF = 0.50%  (supervisory_table, IR)
AddOn_IR = Σ over currencies
```

<a id="para-148"></a>
### Step 4b. FX add-on (Ch.7 para 148-149; CRE52.58-59)

The hedging set is one currency pair. `AddOn(pair) = SF × |Σ D|`, with SF = 4%. `AddOn_FX` is the sum over the pairs.

<a id="para-150"></a>
### Step 4c. Credit add-on (Ch.7 para 150-154; CRE52.60-64)

All credit trades form one hedging set. Each entity (`REFERENCE`) is aggregated first: `AddOn(entity) = SF × Σ D`, where SF is taken by
rating for a single name (AAA 0.38% … CCC 6%) and by IG / SG for an index. The entities are then combined with the correlation ρ: 50% for a
single name, 80% for an index.

```
AddOn_CREDIT = √( (Σ ρ × AddOn(entity))² + Σ (1 − ρ²) × AddOn(entity)² )
```

<a id="para-156"></a>
### Step 4d. Equity add-on (Ch.7 para 156; CRE52.66-67)

The equity add-on takes the same form as credit. SF is 32% for a single name and 20% for an index; ρ is 50% for a single name and 80% for an
index.

<a id="para-159"></a>
### Step 4e. Commodity add-on (Ch.7 para 159-161; CRE52.68-70)

There are four hedging sets: energy, metals, agricultural and other. Within a hedging set, each commodity type (`REFERENCE`) is aggregated
first with the SF of its subclass: electricity 40%, the others 18%. The types are then combined with ρ = 40%, in the same form as credit. The
hedging sets are added.

<a id="para-162"></a>
### The supervisory table (Ch.7 para 162, Table 2; CRE52.72)

| Asset class | Subclass | SF | ρ | σ |
|---|---|---|---|---|
| Interest rate | any currency | 0.50% | — | 50% |
| FX | any pair | 4.0% | — | 15% |
| Credit, single name | AAA, AA / A / BBB / BB / B / CCC | 0.38%, 0.38% / 0.42% / 0.54% / 1.06% / 1.6% / 6.0% | 50% | 100% |
| Credit, index | IG / SG | 0.38% / 1.06% | 80% | 80% |
| Equity | single name / index | 32% / 20% | 50% / 80% | 120% / 75% |
| Commodity | electricity / oil and gas, metals, agricultural, other | 40% / 18% | 40% | 150% / 70% |

<a id="para-119"></a>
### Step 5. Aggregate add-on and PFE (Ch.7 para 119; CRE52.24)

```
AddOn_aggregate = AddOn_IR + AddOn_FX + AddOn_CREDIT + AddOn_EQUITY + AddOn_COMMODITY
PFE = multiplier × AddOn_aggregate
```

<a id="para-117"></a>
### Step 6. The PFE multiplier (Ch.7 para 117-118; CRE52.22-23)

```
multiplier = min(1, F + (1 − F) × exp((V − C) / (2 × (1 − F) × AddOn_aggregate)))       F = multiplier_floor = 5%
```

The multiplier is 1 while V − C is not negative. It falls towards 5% as the set becomes over-collateralised or out of the money.

<a id="para-93"></a>
### Step 7. EAD (Ch.7 para 93; CRE52.1-2)

```
EAD = α × (RC + PFE)                      α = alpha = 1.4
EAD (margined) = min(EAD margined, EAD of the same set unmargined)
```

The margined set's EAD is capped at the EAD it would have unmargined (CRE52.2). The unmargined figure uses RC = max(V − C, 0) and the
unmargined maturity factors. The page and the record show `EAD_UNMARGINED` and `CAPPED` beside the EAD.

## 3. Worked examples per asset class, unmargined and margined

Each example below is the text `python -m sa_ccr explain` prints for the netting set shown. The examples marked BCBS are the Basel Committee's
own worked examples (BCBS 279, Annex 4, 2014, in the units used there). Their published totals (EAD 569, 381, 5,406, and add-ons 347, 282,
3,841) are tests of the module. The FX and equity examples are the module's own, worked to the same paragraphs; there is no published example
for them.

### 3.1 Interest rate, unmargined (BCBS example 1)

Two USD swaps and one EUR swaption: three buckets in USD offset one another; the EUR swaption is a bought put on the rate.

```
Netting set X, unmargined: EAD 569
1. Net value V and collateral C: V = Σ MTM = 60.00; C = VM 0.00 + NICA 0.00 = 0.00 [Ch.7 para 98, 105]
2. Replacement cost: RC = max(V − C, 0) = max(60.00, 0) = 60.00 [Ch.7 para 105]
3. Trade 1 (IR USD): d = 10,000 × SD 7.869387 = 78,694; δ = +1; MF = 1.000000; D = δ × d × MF = 78,694 [Ch.7 para 124-143]
4. Trade 2 (IR USD): d = 10,000 × SD 3.625385 = 36,254; δ = −1; MF = 1.000000; D = δ × d × MF = −36,254 [Ch.7 para 124-143]
5. Trade 3 (IR EUR): d = 5,000 × SD 7.485592 = 37,428; δ = −Φ(−d1), d1 = 0.614643 → −0.269395; MF = 1.000000; D = δ × d × MF = −10,083 [Ch.7 para 124-143]
6. Add-on IR: EUR: EN = √(D1² + D2² + D3² + 1.4 D1D2 + 1.4 D2D3 + 0.6 D1D3) over bucket 3 −10,083 = 10,083; AddOn = 0.50% × EN = 50; USD: EN = √(D1² + D2² + D3² + 1.4 D1D2 + 1.4 D2D3 + 0.6 D1D3) over bucket 2 −36,254, bucket 3 78,694 = 59,270; AddOn = 0.50% × EN = 296; AddOn_IR = 347 [Ch.7 para 147]
7. Aggregate add-on: IR 347 = 347 [Ch.7 para 119]
8. Multiplier: min(1, 0.05 + 0.95 × exp((V − C) / (2 × 0.95 × AddOn))) = min(1, 0.05 + 0.95 × exp(60.00 / (2 × 0.95 × 347))) = 1.000000 [Ch.7 para 117-118] (1 while V − C is not negative)
9. PFE: PFE = multiplier × AddOn = 1.000000 × 347 = 347 [Ch.7 para 119]
10. EAD: EAD = 1.4 × (RC + PFE) = 1.4 × (60 + 347) = 569 [Ch.7 para 93]
```

### 3.2 FX, unmargined

Two EURUSD forwards that partly offset each other (the 6-month one has MF √0.5) and one USDJPY forward.

```
Netting set X, unmargined: EAD 807,608
1. Net value V and collateral C: V = Σ MTM = 90,000.00; C = VM 0.00 + NICA 0.00 = 0.00 [Ch.7 para 98, 105]
2. Replacement cost: RC = max(V − C, 0) = max(90,000.00, 0) = 90,000.00 [Ch.7 para 105]
3. Trade F1 (FX EURUSD): d = 10,000,000; δ = +1; MF = 1.000000; D = δ × d × MF = 10,000,000 [Ch.7 para 124-143]
4. Trade F2 (FX EURUSD): d = 4,000,000; δ = −1; MF = 0.707107; D = δ × d × MF = −2,828,427 [Ch.7 para 124-143]
5. Trade F3 (FX USDJPY): d = 5,000,000; δ = +1; MF = 1.000000; D = δ × d × MF = 5,000,000 [Ch.7 para 124-143]
6. Add-on FX: EURUSD: AddOn = 4.00% × |7,171,573| = 286,863; USDJPY: AddOn = 4.00% × |5,000,000| = 200,000; AddOn_FX = 486,863 [Ch.7 para 148-149]
7. Aggregate add-on: FX 486,863 = 486,863 [Ch.7 para 119]
8. Multiplier: min(1, 0.05 + 0.95 × exp((V − C) / (2 × 0.95 × AddOn))) = min(1, 0.05 + 0.95 × exp(90,000.00 / (2 × 0.95 × 486,863))) = 1.000000 [Ch.7 para 117-118] (1 while V − C is not negative)
9. PFE: PFE = multiplier × AddOn = 1.000000 × 486,863 = 486,863 [Ch.7 para 119]
10. EAD: EAD = 1.4 × (RC + PFE) = 1.4 × (90,000 + 486,863) = 807,608 [Ch.7 para 93]
```

### 3.3 Credit, unmargined (BCBS example 2)

Two single-name CDS (AA and BBB) and an IG index CDS. V is negative, so the multiplier falls below 1.

```
Netting set X, unmargined: EAD 381
1. Net value V and collateral C: V = Σ MTM = −20.00; C = VM 0.00 + NICA 0.00 = 0.00 [Ch.7 para 98, 105] (V − C below zero lowers the multiplier)
2. Replacement cost: RC = max(V − C, 0) = max(−20.00, 0) = 0.00 [Ch.7 para 105]
3. Trade 4 (CREDIT): d = 10,000 × SD 2.785840 = 27,858; δ = +1; MF = 1.000000; D = δ × d × MF = 27,858 [Ch.7 para 124-143]
4. Trade 5 (CREDIT): d = 10,000 × SD 5.183636 = 51,836; δ = −1; MF = 1.000000; D = δ × d × MF = −51,836 [Ch.7 para 124-143]
5. Trade 6 (CREDIT): d = 10,000 × SD 4.423984 = 44,240; δ = +1; MF = 1.000000; D = δ × d × MF = 44,240 [Ch.7 para 124-143]
6. Add-on CREDIT: CREDIT: CDX.IG 0.38% × 44,240 = 168 (ρ 0.8), Firm A 0.38% × 27,858 = 106 (ρ 0.5), Firm B 0.54% × −51,836 = −280 (ρ 0.5); AddOn = √((Σ ρ AddOn)² + Σ (1 − ρ²) AddOn²) = √(47² + 77,344) = 282; AddOn_CREDIT = 282 [Ch.7 para 150-154]
7. Aggregate add-on: CREDIT 282 = 282 [Ch.7 para 119]
8. Multiplier: min(1, 0.05 + 0.95 × exp((V − C) / (2 × 0.95 × AddOn))) = min(1, 0.05 + 0.95 × exp(−20.00 / (2 × 0.95 × 282))) = 0.965208 [Ch.7 para 117-118]
9. PFE: PFE = multiplier × AddOn = 0.965208 × 282 = 272 [Ch.7 para 119]
10. EAD: EAD = 1.4 × (RC + PFE) = 1.4 × (0 + 272) = 381 [Ch.7 para 93]
```

### 3.4 Equity, unmargined

A single-stock forward and a sold 6-month call on an index.

```
Netting set X, unmargined: EAD 835,361
1. Net value V and collateral C: V = Σ MTM = 10,000.00; C = VM 0.00 + NICA 0.00 = 0.00 [Ch.7 para 98, 105]
2. Replacement cost: RC = max(V − C, 0) = max(10,000.00, 0) = 10,000.00 [Ch.7 para 105]
3. Trade E1 (EQUITY): d = 2,000,000; δ = +1; MF = 1.000000; D = δ × d × MF = 2,000,000 [Ch.7 para 124-143]
4. Trade E2 (EQUITY): d = 3,000,000; δ = −Φ(d1), d1 = 0.191210 → −0.575819; MF = 0.707107; D = δ × d × MF = −1,221,497 [Ch.7 para 124-143]
5. Add-on EQUITY: EQUITY: ACME 32.00% × 2,000,000 = 640,000 (ρ 0.5), S&P 500 20.00% × −1,221,497 = −244,299 (ρ 0.8); AddOn = √((Σ ρ AddOn)² + Σ (1 − ρ²) AddOn²) = √(124,560² + 328,685,602,969) = 586,686; AddOn_EQUITY = 586,686 [Ch.7 para 156]
6. Aggregate add-on: EQUITY 586,686 = 586,686 [Ch.7 para 119]
7. Multiplier: min(1, 0.05 + 0.95 × exp((V − C) / (2 × 0.95 × AddOn))) = min(1, 0.05 + 0.95 × exp(10,000.00 / (2 × 0.95 × 586,686))) = 1.000000 [Ch.7 para 117-118] (1 while V − C is not negative)
8. PFE: PFE = multiplier × AddOn = 1.000000 × 586,686 = 586,686 [Ch.7 para 119]
9. EAD: EAD = 1.4 × (RC + PFE) = 1.4 × (10,000 + 586,686) = 835,361 [Ch.7 para 93]
```

### 3.5 Commodity, unmargined (BCBS example 3)

Two crude oil forwards in the energy hedging set (one of 9 months, MF √0.75) and a silver forward in metals.

```
Netting set X, unmargined: EAD 5,406
1. Net value V and collateral C: V = Σ MTM = 20.00; C = VM 0.00 + NICA 0.00 = 0.00 [Ch.7 para 98, 105]
2. Replacement cost: RC = max(V − C, 0) = max(20.00, 0) = 20.00 [Ch.7 para 105]
3. Trade 7 (COMMODITY ENERGY): d = 10,000; δ = +1; MF = 0.866025; D = δ × d × MF = 8,660 [Ch.7 para 124-143]
4. Trade 8 (COMMODITY ENERGY): d = 20,000; δ = −1; MF = 1.000000; D = δ × d × MF = −20,000 [Ch.7 para 124-143]
5. Trade 9 (COMMODITY METALS): d = 10,000; δ = +1; MF = 1.000000; D = δ × d × MF = 10,000 [Ch.7 para 124-143]
6. Add-on COMMODITY: ENERGY: Crude oil 18.00% × −11,340 = −2,041 (ρ 0.4); AddOn = √((Σ ρ AddOn)² + Σ (1 − ρ²) AddOn²) = √(−816² + 3,499,701) = 2,041; METALS: Silver 18.00% × 10,000 = 1,800 (ρ 0.4); AddOn = √((Σ ρ AddOn)² + Σ (1 − ρ²) AddOn²) = √(720² + 2,721,600) = 1,800; AddOn_COMMODITY = 3,841 [Ch.7 para 159-161]
7. Aggregate add-on: COMMODITY 3,841 = 3,841 [Ch.7 para 119]
8. Multiplier: min(1, 0.05 + 0.95 × exp((V − C) / (2 × 0.95 × AddOn))) = min(1, 0.05 + 0.95 × exp(20.00 / (2 × 0.95 × 3,841))) = 1.000000 [Ch.7 para 117-118] (1 while V − C is not negative)
9. PFE: PFE = multiplier × AddOn = 1.000000 × 3,841 = 3,841 [Ch.7 para 119]
10. EAD: EAD = 1.4 × (RC + PFE) = 1.4 × (20 + 3,841) = 5,406 [Ch.7 para 93]
```

### 3.6 Margined: the interest rate trades of 3.1 under a weekly margin agreement

The margin terms of BCBS example 5: threshold 0, MTA 5, NICA 150, VM held 50, margin every 5 business days. The MPOR is 10 + 5 − 1 = 14 days, so every trade has MF = 1.5 × √(14 / 250). The collateral exceeds V, so RC is 0 and the multiplier falls. The margined EAD is then compared with the same set unmargined.

```
Netting set X, margined: EAD 99
1. Net value V and collateral C: V = Σ MTM = 60.00; C = VM 50.00 + NICA 150.00 = 200.00 [Ch.7 para 98, 105] (V − C below zero lowers the multiplier)
2. Replacement cost (margined): RC = max(V − C, TH + MTA − NICA, 0) = max(−140.00, 0.00 + 5.00 − 150.00, 0) = 0.00 [Ch.7 para 112-114] (MPOR 14 days, MF = 1.5 × √(MPOR / 250) for every trade)
3. Trade 1 (IR USD): d = 10,000 × SD 7.869387 = 78,694; δ = +1; MF = 0.354965; D = δ × d × MF = 27,934 [Ch.7 para 124-143]
4. Trade 2 (IR USD): d = 10,000 × SD 3.625385 = 36,254; δ = −1; MF = 0.354965; D = δ × d × MF = −12,869 [Ch.7 para 124-143]
5. Trade 3 (IR EUR): d = 5,000 × SD 7.485592 = 37,428; δ = −Φ(−d1), d1 = 0.614643 → −0.269395; MF = 0.354965; D = δ × d × MF = −3,579 [Ch.7 para 124-143]
6. Add-on IR: EUR: EN = √(D1² + D2² + D3² + 1.4 D1D2 + 1.4 D2D3 + 0.6 D1D3) over bucket 3 −3,579 = 3,579; AddOn = 0.50% × EN = 18; USD: EN = √(D1² + D2² + D3² + 1.4 D1D2 + 1.4 D2D3 + 0.6 D1D3) over bucket 2 −12,869, bucket 3 27,934 = 21,039; AddOn = 0.50% × EN = 105; AddOn_IR = 123 [Ch.7 para 147]
7. Aggregate add-on: IR 123 = 123 [Ch.7 para 119]
8. Multiplier: min(1, 0.05 + 0.95 × exp((V − C) / (2 × 0.95 × AddOn))) = min(1, 0.05 + 0.95 × exp(−140.00 / (2 × 0.95 × 123))) = 0.572089 [Ch.7 para 117-118]
9. PFE: PFE = multiplier × AddOn = 0.572089 × 123 = 70 [Ch.7 para 119]
10. EAD: EAD margined = 1.4 × (0 + 70) = 99; unmargined = 1.4 × (0 + 0.818139 × 347) = 397; EAD = 99 [Ch.7 para 93; CRE52.2] (the margined EAD is the smaller)
```

The other BCBS examples are tests too. Example 4 (examples 1 and 2 in one netting set) gives add-on 629 and EAD 936. Example 5 (examples 1
and 3, margined weekly) gives add-on 1,401 and EAD 1,879. Both are in `tests/test_sa_ccr_py_maths.py`, along with seven further hand-worked
sets (S1–S7: a swap and its negative-value twin, three maturity buckets, FX by currency pair, an index option, a margined set capped at its
unmargined EAD with disputes, credit index and single name, and a shifted swaption).

## 4. The parameters

Every number of the method is in `python/sa_ccr/saccr-parameters.yaml`. Each entry carries its OSFI paragraph (`osfi:`) and its Basel
paragraph (`basel:`); no number is written in the code. A request's `parameters-file` option names another file in the same form, for
example a file with next year's values. The file's `version` is written on every row (`PARAMS_VERSION`).

| Entry | Value | Paragraph | What-if |
|---|---|---|---|
| `alpha` | 1.4 | Ch.7 para 93; CRE52.1 | yes, 1 to 3 |
| `multiplier_floor` | 5% | Ch.7 para 118; CRE52.23 | yes, 0 to 1 |
| `supervisory_duration_rate` | 5% | Ch.7 para 127; CRE52.34 | yes, 0.0001 to 0.5 |
| `time` | 250 business days a year, floor 10 days | Ch.7 para 127, 139-140 | |
| `mpor_floors` | 10 / 5 cleared / 20; over 5,000 trades; disputes over 2 double it | Ch.7 para 141-142 | |
| `margined_maturity_factor` | 1.5 | Ch.7 para 143 | |
| `ir_maturity_buckets` | 1 and 5 years | Ch.7 para 147 | |
| `ir_bucket_correlations` | 1.4, 1.4, 0.6 | Ch.7 para 147 | |
| `basis_factor`, `volatility_factor` | 0.5, 5 | Ch.7 para 137-138, 164 | |
| `cdo_delta` | 15, 14 | Ch.7 para 133 | |
| `supervisory_table` | the table of section 2 | Ch.7 para 162 | |
| `proxy` | the exposure what-if's reading of an asset class (marked `ours: true`, not a regulatory value) | — | |

The what-if values change a figure for the request that sends them, and nothing else. The answer says which values were used.

## 5. The page

The page is opened from the menu (SA-CCR), by the word `CCRPLAY` or at `/m/sa_ccr_py/capital`. It is built for a phone first: one column of
cards, with the cards side by side on a wider screen. It has four tabs.

- **Capital.** The header reads "Banking · Counterparty credit · <date>". The first card holds the day's total EAD, then the replacement cost,
  PFE and number of netting sets in three columns, then the rule "EAD = 1.4 × (RC + PFE) · OSFI CAR ch. 7". The next card shows the add-ons by
  asset class as horizontal bars: each class summed over the netting sets, before each set's multiplier. The last card lists the largest
  netting sets, each with its name, margined or unmargined, and its EAD. Tapping one opens it on the Explain tab. A date field picks another
  business date.
- **Explain.** One netting set: its counterparty, whether it is margined, and the CSA threshold, MTA and NICA. Then the EAD step by step, each
  formula on its own line with its paragraph as a link into this guide: V and C, RC, each trade, each asset class's add-on, the aggregate
  add-on, the multiplier, PFE and EAD. Then the interest rate hedging sets as bars, with the supervisory factor and the bucket correlations.
  The button "Open in playground" loads the set into the Playground.
- **Playground.** Section 6.
- **Files.** Links to the day's total and the netting set's record. Each record view has a Download menu (CSV, JSON Lines) and Print (PDF),
  made for the reader's role (section 9).

The page computes nothing itself: every figure is a cell of the engine's answer.

### The SA-CCR record and the bank's own figure

`SACCR <id>` opens one row of the day's EAD (`SACCR SACCR-20261218-TOTAL`, or a netting set's row such as `SACCR-20261218-NS-NS-0003`). `SACCR`
is this module's word alone. When the bank supplies its own SA-CCR figures (the kind `sa-ccr`, computed by another engine), a netting set's row
carries a panel "Supplied by the bank: the same netting set": the supplied record, its EAD, this module's EAD, the difference (supplied minus
here), and the supplied replacement cost and add-on. A row with no supplied figure for its netting set says "No SA-CCR figure supplied
for this netting set". One function
answers SA-CCR; the supplied figure is set beside it, never in its place.

The supplied figures were Banking's kind; they moved here whole, with their contract and their page (`CCRSUP <id>`, for example
`CCRSUP SACCR-NS-0003`), which shows the add-on by asset class, the hedging sets and a check of the EAD identity
alpha × (RC + multiplier × add-on). Their table did not move: `credit.sa-ccr` of the lake `demo`, so a site loads them exactly as before
(the data guide gives the command). A netting set record of another module that names a supplied figure in its field `SACCR` links to it.

## 6. The Playground

The Playground computes one netting set of 1 to 50 trades on the server again whenever the book changes.

- It opens with the demo book (`python/sa_ccr/playground-book.yaml`): BCBS examples 1 to 3 together with an FX forward and an equity option,
  in one margined set. Its EAD is 2,347,926.78.
- "Open in playground" on the Explain tab loads a netting set of the lake instead.

You can:

- edit any cell of the terms or the trades;
- paste cells copied from a spreadsheet;
- add or remove a trade;
- change the three what-if parameters in the Parameters grid.

The answer shows:

- four tiles: EAD, RC, PFE and the multiplier;
- each trade's SD, δ, MF and D;
- each hedging set's and asset class's add-on with its paragraph;
- the steps of section 2;
- every parameter in use with its paragraph.

A trade that cannot be computed is refused in words that name it and give its code, for example `trade T7 of NS-DEMO: the maturity M is the
remaining life in years, above 0 [SACCR-D11]`. The engine's Playground outputs are `saccr-playground` (`book-from`: `demo` or `given`, with `terms` and `book`), which computes a book,
and `saccr-book` (one netting set of the lake) and `saccr-demo-book`, which give the rows to edit. A Playground of the demo book, or of trades you type, needs no data loaded.

## 7. The exposure what-if and pre-deal proxy

Banking's exposure what-if (method `addon`) and its pre-deal check without a template estimate a candidate trade's add-on as
`SF × d × |δ| × √(min(t, M))`. The scale `SF × d × |δ|` is this module's answer: Banking asks the engine `sa-ccr` for its output
`saccr-proxy` by engine id, and holds no SA-CCR figure of its own.

The proxy reads each candidate's asset class from its words, as listed under `proxy` in the parameter file:

- `fx` or `foreign`: FX at 4%;
- `credit`: a BBB single name at 0.54%;
- `equity` or `structured`: a single equity name at 32%;
- `commodity`: other commodity at 18%;
- anything else: interest rate at 0.5%, with d the notional times the supervisory duration over the candidate's life.

```
python -m sa_ccr proxy --asset-class FX --notional 10000000
'FX' reads as FX: scale = SF 4.00% x d (10,000,000 = 10,000,000.00) x |delta| 1 = 400,000.00  [Ch.7 para 162 (Table 2); …]
```

When the module is not installed or is off, those two Banking features answer `503 DRS-1022` with words saying so. The exact method
(`paths`, or a pre-deal check LIKE a booked trade) does not need the module. Banking's exposure guide has the details.

## 8. The engine on the engine host

The engine `sa-ccr` (class `sa_ccr.engines:SaCcr`) runs on the engine host through the Python worker shell, with no Java. `module.yaml` names
it (`engines.python`). `tools/refresh_engines.py` writes its descriptor (`engines/descriptors/sa-ccr.engine.yaml`) and its settings
(`engines/sa-ccr.yaml`) from the package; `--check` fails when either is stale. Its outputs:

| Output | Needs | Params | Rows |
|---|---|---|---|
| `saccr-ead` | `saccr-trades`, `saccr-netting-sets` | `as-of` (blank: the latest), `parameters-file`, what-ifs | TOTAL; each asset class; each counterparty; each netting set; each set's asset classes and hedging sets |
| `saccr-explain` | both | `netting-set`, `as-of` | the steps of section 2 for one set |
| `saccr-book` | both | `netting-set`, `as-of` | one netting set of the lake as the Playground's rows to edit: its terms and trades (at most 50) |
| `saccr-demo-book` | none | — | the demo book as the rows to edit |
| `saccr-playground` | none | `book-from`, `terms`, `book`, what-ifs | the Playground's answer |
| `saccr-proxy` | none | `candidates` (at most 200) | the scale of each candidate (section 7) |

An engine's options (worker count, timeouts, memory) are the worker-shell options in `engines/sa-ccr.yaml`. A site's
`config/engines/sa-ccr.yaml` sits above them.

## 9. Reading from the lake, and who sees what

The engine reads its inputs as the host hands them over from the lake. Each input is read over every date the table holds, the engine picks
the business date, and only the columns the code reads are asked for.

Each input is read as the person who asks, so their row rules hold on every way out. A person whose rule shows some counterparties gets the
EAD, the explanation, the Playground's lake book and the records of those counterparties only. A record of another counterparty is answered
as one that does not exist, both on its page and in the explanation handed to Ask. The raw record and the CSV, JSON Lines and PDF of a
record's view are refused to a limited view. Column masks apply as on every other kind. A role that may not open `saccr-trades` is refused on
each of them. The module's server test proves each of these cells.

Ask is handed the record's own explanation (`/views/<kind>/<id>/explain`) and the module's knowledge page (`docs/knowledge/sa_ccr_py.md`,
with the glossary in `docs/knowledge/glossary.yaml`).

## 10. Known limitations

- Securities financing transactions (CRE22) and the central-counterparty default fund (para 196 onward) are outside the module.
- Collateral C and NICA are supplied after haircuts; the module does not apply the supervisory haircuts to collateral holdings.
- The EAD is the module's answer; the counterparty's risk weight and the risk-weighted assets belong to the bank's capital engine.
- The trades' classification (asset class, hedging set, subclass, rating, the times S, E, M, T) is supplied; the module does not map product
  types to it.
- A netting set of more than 50 trades opens in the Playground only through its record and Explain; `saccr-book` refuses it in words.
- Each input table must hold every column of its kind; an optional column may be empty on a row, but a missing column is answered as not
  found (the data guide).
- The data shipped with the module is synthetic: about 300 netting sets and 3,000 trades a day over three days, and the bank's own figures
  for twelve of the netting sets on the last day.
- The supplied figures are set beside the module's for the same netting set id only; another system's ids are not mapped to the module's.
- A supplied id must begin `SACCR-` and a letter; an id with a digit after `SACCR-` is taken for one of the module's computed rows.

## COMMANDS

<!-- commands:begin (generated from functions.yaml by tools/functions_doc.py; do not edit by hand) -->

| Engine | Word | Kind it writes | Reads | What it does | Worked example |
|---|---|---|---|---|---|
| `SaCcr` | `SACCR` | `saccr-ead` | `saccr-trades`, `saccr-netting-sets` | SA-CCR exposure at default (OSFI CAR Ch.7 para 93-162) of the supplied trades and margin terms, per netting set, asset class and hedging set. | `SaCcr('FX forward EURUSD 10,000,000, 1 year, unmargined, MTM 0') = 560000` |

<!-- commands:end -->

The command line without a server is in section 1.
