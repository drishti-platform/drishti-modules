---
pack: climate-and-emissions
module: climate-and-emissions
domain: climate
version: 0.1.0
kinds: [emission-country, emission-asset, hazard-zone, corporate-emission, financed-emission]
data: public or synthetic only; every figure is shown as supplied (Drishti never prices or models)
---
# Climate and emissions pack

Emissions by country, sector and facility, hazard indicators by place, and the corporate and financed emissions a customer supplies (shown as supplied; nothing is modelled).

| Kind | Command | What it holds |
|---|---|---|
| `emission-country` | `CLEC` | Emissions of one country, sector, gas and year as published by an inventory. |
| `emission-asset` | `CLEA` | Emissions of one facility, month and gas as estimated by the source; shown as supplied. |
| `hazard-zone` | `CLHZ` | A hazard rating of a country or region for one peril, scenario and horizon, as published by an index. |
| `corporate-emission` | `CLCO` | Emissions a company reports for one year and scope, as supplied. |
| `financed-emission` | `CLFE` | Financed emissions of one exposure at a date; attribution and tonnes are supplied, never computed here. |

Columns, keys, partitioning and sources: [../../docs/DATA_GUIDE.md](../../docs/DATA_GUIDE.md).
