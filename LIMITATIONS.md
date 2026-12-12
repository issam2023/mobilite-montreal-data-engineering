# Limitations and additional data to collect

## What the current marts cannot tell us
- Why a rider chose BIXI or another transport mode.
- Whether a bike or dock was available at the exact time someone wanted one.
- The rider's identity or trip purpose (and these should not be inferred).
- Whether weather caused a change in ridership; association is not causation.
- Fully comparable station-level trends across eras where station keys change from codes to normalized names.
- Member/non-member share after 2021/2022 where the source no longer provides the member flag.

## Data to request from BIXI / the City of Montréal
- A stable native ride identifier across releases.
- A station identifier crosswalk that preserves station identity across years.
- Bike type and an e-bike indicator, if collected and shareable.
- Dock capacity and station status/availability history.
- Documented station openings, closures, relocations, and maintenance periods.
- Data dictionary and versioned schema-change notices.

## Monitoring to add
- File arrival, file size, row count, checksum, and schema era.
- Null rates, duplicate rates, out-of-range durations, and coordinate validity.
- Weather API completeness and missing-hour rates.
- Pipeline duration, failure/exit code, and retry count.
- Gold row counts and idempotency checks after every scheduled run.
