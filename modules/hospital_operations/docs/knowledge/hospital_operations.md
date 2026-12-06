# Hospital operations

Admissions, beds, waiting times, theatres and staffing for hospitals; synthetic data, live tables

## Kinds

- **A hospital or site** (`HOFA`, kind `facility`): A hospital or site.
- **A ward or unit** (`HOWD`, kind `ward`): A ward or unit.
- **Occupancy per ward per day (midnight and peak)** (`HOBC`, kind `bed-census`): Occupancy per ward per day (midnight and peak).
- **One admission (pseudonymous)** (`HOAD`, kind `admission`): One admission (pseudonymous).
- **Waiting list position summary per specialty** (`HOWT`, kind `waiting-time`): Waiting list position summary per specialty.
- **A scheduled theatre session** (`HOTS`, kind `theatre-session`): A scheduled theatre session.
- **Staff on duty per ward and shift** (`HOSF`, kind `staffing`): Staff on duty per ward and shift.

## Glossary

- **facility**: a hospital or site
- **ward**: a ward or unit
- **bed-census**: occupancy per ward per day (midnight and peak)
- **admission**: one admission (pseudonymous)
- **waiting-time**: waiting list position summary per specialty
- **theatre-session**: a scheduled theatre session
- **staffing**: staff on duty per ward and shift
- **Bed census**: Beds open and occupied per ward and day.
- **Pseudonymous reference**: A stable token that stands for a person without naming them; masked by default.
