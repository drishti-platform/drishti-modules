# Catastrophe exposure

Insured locations by peril zone on maps, accumulation against capacity, and model losses shown as supplied

## Kinds

- **Insured location** (`CATLC`, kind `cat-location`): An insured location with its coordinates, occupancy, construction and total insured value as the policy system supplied them.
- **Peril zone** (`CATZN`, kind `cat-peril-zone`): A zone of one peril with the hazard class the hazard-data provider supplied and a reference to its boundary.
- **Location zone** (`CATLZ`, kind `cat-location-zone`): The assignment of a location to the zone of a peril, with who geocoded it and how precisely.
- **Zone accumulation** (`CATAC`, kind `cat-accumulation`): The sum of the supplied insured values in a zone against its capacity, as the accumulation system supplied it.
- **Model loss** (`CATML`, kind `cat-model-loss`): A loss at a return period as a catastrophe model produced it elsewhere and supplied it; shown, never modelled here.
- **Catastrophe event** (`CATEV`, kind `cat-event`): A named catastrophe event with its peril, date and region, for filtering locations and losses.

## Glossary

- **Peril**: A cause of catastrophe loss: flood, earthquake, windstorm, wildfire, hail.
- **Accumulation**: The sum of insured values exposed to one peril in one zone.
- **TIV**: Total insured value of a location, as supplied.
- **Hazard class**: A provider's rating of how exposed a zone is, as supplied.
- **Return period**: The average years between losses of at least a given size, as a model reports it.
- **Geocoding**: Turning an address into coordinates and a zone.
- **Capacity**: The accumulation underwriting is willing to hold in a zone.
