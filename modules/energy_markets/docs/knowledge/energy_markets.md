# Energy markets

Power and gas prices, load, generation mix, storage and outages, as published by market operators and agencies

## Kinds

- **Energy hub** (`EHUB`, kind `energy-hub`): A power hub, zone or balancing area, or a gas hub, with its market, area code, country, time zone and price unit.
- **Power price** (`PWR`, kind `power-price`): An hourly power price at a hub, day-ahead or real-time, in the hub's price unit.
- **Power load** (`PLOAD`, kind `power-load`): Hourly demand in an operator area with the operator's own day-ahead forecast beside it.
- **Generation mix** (`PGEN`, kind `generation-mix`): Hourly net generation of an area by normalised fuel, with the source's own fuel label kept.
- **Gas price** (`GASP`, kind `gas-price`): A gas hub's daily price, spot or day-ahead.
- **Gas storage** (`GSTO`, kind `gas-storage`): Weekly working gas in storage by region, with the agency's own five-year band as published.
- **Outage** (`OUTG`, kind `outage`): A plant or unit outage with its capacity, unavailable capacity, type and window; one row per version.

## Glossary

- **LMP**: Locational marginal price: the price of a megawatt-hour at one node or hub, which can differ by place because of congestion and losses.
- **Hub**: A reference point or zone a market publishes prices for, for example a trading hub or a bidding zone.
- **Day-ahead**: A price or forecast fixed the day before delivery, as the operator publishes it.
- **Real-time**: A price settled for the interval itself, as the operator publishes it.
- **Hour ending**: The hour number 1 to 24 of a delivery day, named by the end of the hour; 25 on the day clocks go back.
- **MW**: Megawatt: a rate of power. Load and generation are published in MW per interval.
- **MWh**: Megawatt-hour: energy. A price is quoted per MWh.
- **MMBtu**: One million British thermal units: the unit gas is priced in in North America.
- **Bcf**: Billion cubic feet: the unit gas in storage is reported in.
- **Planned outage**: Capacity taken out of service on a schedule; a forced outage is an unplanned loss of capacity.
