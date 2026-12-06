# Energy analytics

Statistics on the energy_markets tables: price profile, volatility, hub correlation, price duration, mix share, load-price fit, storage band; a module written entirely in Python

## Kinds

- **Price profile** (`PPROF`, kind `price-profile`): Per hub, day and price type: average, peak, off-peak, minimum and maximum price and the hours above a threshold.
- **Price volatility** (`PVOL`, kind `price-volatility`): Per hub, the annualised volatility of the daily log changes of the daily average price over a rolling window.
- **Hub correlation** (`HCORR`, kind `hub-correlation`): The pairwise correlation of the hubs' daily average prices over a window, as long-form matrix rows.
- **Price duration** (`PDUR`, kind `price-duration`): A price duration curve per hub and month to date: the price at percentiles 0 to 100 in steps of 5.
- **Mix share** (`MIXSH`, kind `mix-share`): Per operator area and day, each fuel's share of the generation and the area's low-carbon share.
- **Load price fit** (`LPFIT`, kind `load-price-fit`): Per hub and month to date, the straight-line fit of the hourly price on the hourly load of the hub's area.
- **Storage band** (`SBAND`, kind `storage-band`): The latest weekly gas storage of a region against the min/max/average of earlier years for the same week, with the agency's band beside it.

## Glossary

- **Volatility**: Here: the sample standard deviation of daily log price changes times the square root of the days in a year.
- **Log change**: The natural log of today's value over yesterday's; for small moves close to the percentage change.
- **Price duration curve**: The prices of a period sorted from high to low, shown against the share of hours each level is reached or exceeded.
- **Peak and off-peak**: On-peak here: hours ending 7 to 22 Monday to Friday; off-peak: all other hours. No holiday calendar.
- **Correlation**: Pearson coefficient between two series, from -1 to 1. High correlation of price levels does not mean one drives the other.
- **Low-carbon share**: The share of generation from nuclear, hydro, wind and solar in an area's day.
- **R squared**: The share of the variation of one series a straight-line fit on another accounts for, 0 to 1.
- **Storage band**: The minimum, maximum and average of working gas for the same week of earlier years.
