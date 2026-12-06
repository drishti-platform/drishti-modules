# Asset management

Funds, benchmarks, holdings, exposure breakdowns, look-through, NAV and performance as supplied

## Kinds

- **Benchmark** (`AMGBM`, kind `am-benchmark`): A reference index a fund is measured against, with its provider and currency.
- **Fund** (`AMGFD`, kind `am-fund`): A fund or mandate with its strategy, base currency, domicile, benchmark and manager.
- **Holding** (`AMGHD`, kind `am-holding`): A position of a fund at a business date with its market value and weight as the accounting system supplied them.
- **Benchmark constituent** (`AMGBC`, kind `am-benchmark-constituent`): A member of a benchmark with its weight as the index provider supplied it.
- **Exposure breakdown** (`AMGEX`, kind `am-exposure`): A fund's weight by sector, country, asset class or currency, as the reporting system supplied it.
- **Look-through link** (`AMGLT`, kind `am-lookthrough`): A fund that holds another fund, with the weight of the underlying fund in the parent.
- **Net asset value** (`AMGNV`, kind `am-nav`): A fund's NAV, units and NAV per unit for a business date, as fund accounting supplied them.
- **Performance** (`AMGPF`, kind `am-performance`): A fund's return over a period against its benchmark's, as the performance system supplied it.

## Glossary

- **NAV**: Net asset value of a fund, as fund accounting supplies it.
- **Benchmark**: The index a fund is measured against.
- **Look-through**: Seeing the holdings of the funds a fund holds.
- **Active return**: Fund return minus benchmark return, as supplied.
- **Weight**: A holding's share of a fund, in percent.
- **Strategy**: A fund's investment style: equity, fixed income, multi-asset, money market.
- **Mandate**: A segregated account managed for a client.
