# Geography

Countries, admin-1 regions, cities, postal areas and time zones: the join keys of every map

## Kinds

- **Country** (`GEOC`, kind `country`): A country with its ISO 3166-1 codes, region, capital, currency, label point and bounding box.
- **Admin-1 region** (`GEOA`, kind `admin1`): A first-level region of a country (state, province, territory) with its ISO 3166-2 code, label point and bounding box.
- **City** (`GEOT`, kind `city`): A city from GeoNames with its country, admin-1 region, position, population and time zone.
- **Postal area** (`GEOP`, kind `postal-area`): A postal code of a country with its place, region and representative point (GeoNames).
- **Time zone** (`GEOZ`, kind `time-zone`): An IANA time zone with the countries that use it, its standard and daylight offsets and the tz database release.
- **Boundary** (`GEOB`, kind `boundary`): A simplified outline of a country or admin-1 region, as a GeoJSON object, for the Elements maps.

## Glossary

- **ISO 3166**: The international standard of country and region codes: alpha-2 (CA), alpha-3 (CAN), numeric (124) and, for regions, ISO 3166-2 (CA-ON).
- **Admin-1**: The first level below a country: a state, province, territory or region, keyed by its ISO 3166-2 code.
- **IANA time zone**: A time zone named by the IANA database, for example America/Toronto; it carries the standard and daylight offsets.
- **Centroid**: The label point of a place on a map; for a country, Natural Earth's label point rather than a geometric centre.
- **Bounding box**: The west, south, east and north limits of a place in degrees, used to fit a map to it.
- **Boundary**: A simplified GeoJSON outline of a country or admin-1 region at 110m, 50m or 10m detail, kept in its own table so the map layer reads only what it draws.
