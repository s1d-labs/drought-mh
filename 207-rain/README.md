# Card 207: daily rain in Maharashtra, by district

## Status (25 Dec 2026, stopped at 16:30)

- `rain_district_daily.csv`: 52,704 rows, 36 districts, daily rain in mm from the IMD 0.25 degree grid (imdpune.gov.in Griddata), from 1 Jun 2012.
- The agent stopped before it wrote this README. The circle-wise maharain download (`get_maharain.py`) was cut off; its output is not checked.
- Open: the circle-level table, the full README (sources, gaps, run steps) and a check of the district sums.
- `raw/` (231 MB) is in the bucket only: `mybucket get -r from-box/drought-mh/207-rain/raw 207-rain/raw`.
