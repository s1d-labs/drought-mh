# Card 209: crop loans and overdues by district, Maharashtra

## Status (25 Dec 2026, work stopped at 16:30)

The work is not finished. The final files `crop_loans_district.csv`, `crop_loans_state.csv` and `sources.csv` do not exist yet.

Done:

- `get_slbc_files.py` read the SLBC meeting list and downloaded 101 agenda and minutes PDFs into `raw/slbc/`.
- The live site bankofmaharashtra.bank.in did not answer from the box or from the proxy. The script used the Wayback Machine, read only.
- Agenda and minutes of meetings 170 and 171, and some others, were not found in the Wayback Machine. The live site must supply them.
- `get_slbc_text.py` read 60 PDFs into `raw/slbc_text/`. Three scans are in `raw/ocr-needed/`.
- `get_questions.py` wrote 212 rows in `raw/questions_items.csv` (state KCC, state agriculture credit, DCCB gross NPA for 31 districts in 5 years).
- `questions_rows_unmapped.csv` has 566 other Maharashtra rows from 253 answers. No item is guessed in this file. The file is not in this public copy.
- `districts.py` holds the 36 districts and the old names.

Open:

- The SLBC district tables are not parsed. `get_slbc_tables.py` is written but was not run on all texts.
- The merge script, the final CSV files, `sources.csv` and the asserts are missing.
- The RBI data is not taken. The RBI files give a JavaScript challenge. The Handbook of Statistics on Indian States 2023-24 has a copy in the Wayback Machine.
- The bucket upload of `raw/` is not done.
- The README must be rewritten in full STE after the data is complete.
