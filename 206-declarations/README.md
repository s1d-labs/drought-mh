# Card 206: drought declarations in Maharashtra

## Status (25 Dec 2026, work stopped early by order)

The work is not finished. This section says what is done and what is open.

Done:
- `declarations.csv`: 561 rows. 2018: 151 talukas (GR of 31 Oct 2018, with severity). 2026: 316 talukas (265 from the GR of 25 Sep 2026, 51 from press lists). 2012, 2013, 2015, 2016: district rows from Parliament annexures (94 rows, no taluka names).
- `gr_list.csv`: 11 GRs (2 read in full, others named inside them or in news).
- `year_summary.csv`: 8 years. `pending_2023_candidates.csv`: 42 talukas from a press list of 24 Oct 2023. This is not the final list of 40.
- Scripts: `get_cdx.py`, `get_wayback_gr.py`, `get_parliament.py`, `build_csv.py` (data typed in `curated/data.py`, with asserts).
- `raw/`: 20 Wayback GR PDFs (2015, none about drought), 26 scans in `raw/ocr-needed/` (2012 GRs), CDX lists, Parliament annexures, news pages. Not uploaded to the bucket.

Open:
- 2023: the 40 taluka list and the GR text were not found. The 1,021 circles GR was not read.
- 2019: Rabi 2018-19 (3 talukas, 2 districts, 3 Jun 2019) and the 4,518 villages of 21 Feb 2019 have no place names.
- 2012, 2013, 2015, 2016: no GR opened. Wayback GR files for 2012 are scans (OCR needed). About 150 candidate files in 2015, 2016, 2018, 2019 and 2023 were not downloaded.
- The 14 Oct, 19 Nov and 7 Dec 2026 GRs were not opened.
- The full README (sources, dates read, run steps, manual steps) was not written.

Manual steps: search gr.maharashtra.gov.in in a browser, department Relief and Rehabilitation (and Revenue and Forest for older years), by date. Dates: 23 Aug 2012, 25 and 30 Oct 2012, Jan 2013, 30 Oct 2015, 25 Apr 2016, 1 to 2 Nov 2018, 21 Feb 2019, 3 Jun 2019, 31 Oct 2023, 10 Nov 2023, 14 Oct 2026.
