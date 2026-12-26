# 205 Drought index by taluka (Status)

Status: partly done. The full README is open. This section records the state at the end of the work on 25 Dec 2026.

## What is done

- `get_vedas.py` runs again and skips files in `raw/vedas/`. It wrote `drought_index.csv` with 41,033 rows.
- Source: the VEDAS Krishi-DSS dashboard, https://vedas.sac.gov.in/vapps/krishi_dss/dashboard/. Read on 25 Dec 2026.
- The data calls are the ones the dashboard page makes itself: https://vedas.sac.gov.in/geoentity-services/api/geoentity-sources/20/ (level 20 is the taluka). One call gives the whole state.
- The portal lists 357 talukas in 36 districts. Maharashtra has 358. The missing taluka is not identified.
- Portal names are changed to today's names: Ahmednagar is Ahilyanagar, Raigarh is Raigad, Chhatrapati Sambhajinagar and Dharashiv were already new.

## Rows by indicator (fortnights June to November 2026, 357 talukas each)

| Indicator | Rows | Fortnights |
|---|---|---|
| NDVI_crop_mask, VCI_NDVI, RZSM_deviation | 4,284 each | 12 of 12 |
| MAI | 2,477 | 7 of 12 (the portal has no data for the others); some talukas have no value |
| RF_deviation_cumulative, RF_cumulative_actual_mm, RF_cumulative_normal_mm | 2,856 each | 8 (June to September) |
| Trigger1 SPI and RF, dry spell 2W, 3W, 4W | 2,856 each | 8 (June to September) |

- Trigger-1 on 30 Sep 2026 (the week date used is the last Sunday before): "Yes" in 357 talukas for 2W, 301 for 3W and 164 for 4W. The GR of 25 Sep 2026 names 265. No variant matches it. Do not call these numbers the state trigger.
- The class column follows the dashboard colour classes. A value equal to a limit goes to the upper class.
- Fortnight dates: NDVI and VCI use 16-day MODIS composites that the portal labels the 1st or the 16th. Trigger-1 uses weekly dates. The exact date is in `source_url`.

## Open

- The full README (sources, gaps, manual steps) is not written.
- MRSAC / MahaMADAT: mrsac.gov.in timed out from the box and through `myproxy` (3 tries). No taluka table found. Not checked further.
- NADAMS bulletins on ncfc.gov.in and Bhuvan: not checked live. The archive holds only page shells, with no bulletins.
- Crop sown area is state level only in the portal. Not in the CSV.
- Not done: the upload of `raw/` to the bucket (the coordinator said not to upload).

## Requests

- vedas.sac.gov.in: 110 (11 by hand, 99 by script; see `raw/vedas/requests.log`). mrsac.gov.in: 3, all timed out. Wayback CDX: 1, the service was offline. Other hosts: 0.
