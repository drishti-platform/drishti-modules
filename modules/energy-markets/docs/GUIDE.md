<!--
  Project Drishti · Any data. Any domain. One grammar.

  Copyright (c) 2026 Ashutosh Sinha <ajsinha@gmail.com>.
  All rights reserved.

  PROPRIETARY AND CONFIDENTIAL.

  See the LICENSE file in the root of this repository for the full terms.
-->
# energy-markets: guide

> **Planned design.** Commands, settings and screens are the intended shape; they will be corrected when the module is coded.

## 1. Prepare your environment

A Drishti install (`DRISHTI_HOME`), a running server, a lake section in your `.ini`, and optionally the `geography` module (maps).
Source keys go in the separate secrets file, never in the `.ini` you share:

```ini
[lake.energy]
root = ${site.dir}/lakes/energy
```

```
# secrets.env (names only; values are yours, never printed, never committed)
EIA_API_KEY=...
ENTSOE_TOKEN=...
```

## 2. Install

**UI:** Admin, Modules, Available, `energy-markets`, Install (it offers to install `geography` as an optional companion).
**CLI:**

```
python tools/drishti.py module install --file energy-markets-0.1.0.dmod
python tools/drishti.py module list
```

## 3. Enable per user

Entitle the roles that may see energy data (Admin, Modules, energy-markets, Roles); each entitled user activates it. Activation
adds the Energy lens, the Energy home and the Energy menu to that user only.

## 4. Configure through the app's `.ini`

```ini
[module.energy-markets]
enabled   = true
lake      = lake.energy
sources   = eia,entsoe,aeso,ieso     # which feeds to run (a missing key turns that feed off with a clear message)
areas     = US48,CAISO,ERCOT,PJM,DE_LU,FR,CA-AB,CA-ON
history-days = 30                    # how far back the first refresh loads
```

## 5. Load the data

```
python tools/drishti.py module data energy-markets build --lake lake.energy       # test data -> Delta
python tools/drishti.py module data energy-markets refresh --source eia            # one source, last N days
python tools/drishti.py module data energy-markets verify
```

Refresh scripts write JSONL into the test-data layout; `build` loads them into Delta. Each source is one script and one feed.

## 6. Use it

**In the UI.** Switch to the Energy lens, open the Energy home. Pick an area and a date: prices for the day by hour (day-ahead and
real-time), load against the operator's own forecast, the generation mix stacked by fuel, gas storage against its five-year band,
and the outage list for the area. Every number is the operator's, with its source and time on hover.

**From the command line (planned mnemonics):**

```
python tools/drishti.py cmd PWR  --filter "HUB_ID=ERCOT-HB-NORTH,DELIVERY_DATE=2026-12-01"
python tools/drishti.py cmd GEN  --filter "AREA_ID=CAISO,DELIVERY_DATE=2026-12-01"
python tools/drishti.py cmd GST  --filter "REGION=Lower48" --last 12
python tools/drishti.py cmd OUT  --filter "AREA_ID=PJM,STATE=active"
```

**As Rachana (planned):** `join power-price to energy-hub on HUB_ID` for a price table with the hub's area, zone and time zone.

## 7. Screens it adds

| Screen | Purpose |
|---|---|
| Energy home | the day at a glance for the chosen area |
| Prices | hourly day-ahead and real-time series, spread between them, as supplied |
| Load and mix | load against forecast; generation by fuel |
| Gas and storage | gas hub prices, storage against the historical band |
| Outages | planned and forced outages by unit, fuel and period |
| Feeds (Admin) | each source: last run, rows, last error, missing key |

## 8. What it will not do

It does not forecast, optimise or value. A missing hour is shown missing, with the source and the date that returned nothing.

## Landing page (planned; framework support comes in i9f)

`module.yaml` carries `landing: home:energy   # the Energy home` (a Sutra, route or Home). To open it:

- **UI:** pick `energy-markets` in the module switcher (it lists only modules you are entitled to and have activated).
- **Command line or command box:** `module energy-markets`.

If the module is not active for you, or you are not entitled, the switcher does not list it and `module energy-markets` answers with the reason
(not installed, not entitled, or not activated by you) instead of opening anything.
