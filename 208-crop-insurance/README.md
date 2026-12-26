# Card 208: crop insurance in Maharashtra, by district

## What was asked

Crop insurance data for Maharashtra by district and by year. Scheme: PMFBY. NAIS, MNAIS and WBCIS where they appear.
Items: farmers enrolled, area insured, sum insured, premium, claims reported, claims paid, farmers who got claims.
Seasons: kharif and rabi. When district values are not public, the state totals are the fallback.

## What was found

The district values exist only in Parliament answers. The public portals give no district data (see Sources).
The answers give tables for some years only. The values are not complete for every year and item.

| File | Rows | Content |
|---|---|---|
| `pmfby_district.csv` | 2,254 | district values |
| `pmfby_state_maharashtra.csv` | 402 | state values |

Both files use the same columns. The state file has no `district` column.
Columns: `district, year, season, scheme, item, value, unit, value_base, question_id, source_url, source_date, other_values, flag`.

- `value` is the latest figure, in the unit of the source (`unit`).
- `value_base` is the same figure in rupees, hectares or persons.
- `other_values` lists figures from other answers for the same key: `question_id|date|value unit`.
- `flag` holds notes of the source and the checks.
- `source_url` is empty for answers read from the text. The `question_id` finds the row in `in/questions-maharashtra.tsv`.
- Names of MPs are not copied. Use the `question_id`.

## Items and units

Items: `farmers_enrolled`, `farmers_benefited`, `area_insured_ha`, `sum_insured_rs`, `premium_rs` (gross), `premium_farmer_rs`,
`premium_goi_rs`, `premium_state_rs`, `premium_subsidy_rs`, `claims_reported_rs`, `claims_approved_rs`, `claims_paid_rs`,
`claims_pending_rs`, `applications_rejected`.

Units: `number`, `thousand_number`, `lakh_number` (1 lakh = 100,000), `ha`, `lakh_ha`, `rs_lakh`, `rs_crore` (1 crore = 10 million rupees). `rs_lakh` and `rs_crore` are rupee amounts.

Seasons: `kharif`, `rabi`, `year` (both seasons together), `cumulative` (a range of years is in the `year` column).
Years are written as `2016-17`. Kharif 2016 is `2016-17`.
Schemes: `PMFBY`, `PMFBY+RWBCIS`, `RWBCIS`, `NAIS`, `MNAIS`, `WBCIS`, `all_schemes`.
Use the scheme of the row. Some answers say PMFBY and give the figure for PMFBY plus RWBCIS.

## Coverage

State file (402 rows):

- NAIS, MNAIS and WBCIS by season: 2010-11 to 2015-16.
- PMFBY by season (kharif, rabi): 2016-17 to 2022-23. 2024-25 and kharif 2025-26 have part of the items.
- PMFBY by year: 2016-17 to 2024-25.
- Cumulative figures: 2016-17 to 2024-25, and to February 2026.
- Item count: farmers enrolled 73 rows, claims paid 48, premium 48, area insured 47, claims reported 45, sum insured 8.

District file (2,254 rows). The count of districts is 34 in each table. Mumbai City and Mumbai Suburban have no crop insurance.

| Year | Season | Items |
|---|---|---|
| 2016-17, 2017-18, 2018-19 | year | claims reported, claims paid (scheme PMFBY+RWBCIS), pending |
| 2017-18 | year | farmers enrolled, premium (33 districts, Raigad is missing in the source) |
| 2018-19 | year | farmers enrolled, farmers benefited, premium |
| 2019-20 to 2023-24 | year | farmers enrolled, area insured, claims paid, farmer premium share, farmers benefited (to 2022-23) |
| 2021-22 | kharif and rabi | farmers enrolled (both), claims paid and farmers benefited (kharif) |
| 2024-25 | kharif and rabi | applications rejected |
| 2019-20 to 2023-24, 2020-21 to 2024-25, 2022-23 to 2024-25 | cumulative | farmers enrolled, claims paid, benefited, pending |

District values for one district only: Chandrapur by season 2023-24 and 2024-25, and a soybean claim figure for Parbhani, kharif 2021-22.
Sum insured by district was not found in any answer.

## Sources

- Route 1: the answer text of 794 Parliament answers in `in/questions-maharashtra.tsv` (Lok Sabha and Rajya Sabha, 2000 to 2026).
- Route 2: 27 answer PDFs from sansad.in (`raw/pdf/`). The text is in `raw/pdf_text/`. No scan needed OCR. `raw/ocr-needed/` is empty.
- Route 3: `https://pmfby.gov.in/`. The public pages give no district data. The "Graphical Dashboard"
  (`https://pmfby.gov.in/adminStatistics/graphicalDashboard`) is an embedded Power BI report. On 25 December 2026 it showed
  "This content isn't available". The "Studies" page (`/compendium-files`) holds studies, not statistics. No data was taken.
- Route 4: `https://krishi.maharashtra.gov.in/`. The page "Pradhan Mantri Pik Vima Yojana" (`.../Site/Common/ViewGr.aspx?Doctype=ed5a4ceb-ad07-4189-b236-f9d191d5752d?MenuID=2918`)
  holds no statistics files. The state site has no public crop insurance numbers. No data was taken.
- The first request to each site was on 25 December 2026. The pages are saved in `raw/portal/`.

## District names

The files use the names of today. Old names in the sources:

| Today | Old |
|---|---|
| Chhatrapati Sambhajinagar | Aurangabad |
| Dharashiv | Osmanabad |
| Ahilyanagar | Ahmednagar |

Spelling variants (Bid, Amravari, Chanbdrapur and others) are mapped in `common.py`.
Where a source lists Beed and Bid as two rows, the script adds them (`merge`).

## Checks and flags

- Each unit is in the list of units. Each district is one of the 36 names. The script stops if not.
- `claims_paid_above_reported`: claims paid are higher than claims reported. The rows are kept. Cause: the two figures come from different dates.
  52 district rows and 16 state rows have the flag.
- `other_values_differ_over_1pct`: two answers give figures that differ by more than 1 %. 45 district rows and 76 state rows have the flag.
  Cause: a different "as on" date, a partial season, or a different scheme set. Use `other_values` to see them.
- District sum against state value (`raw/checks.txt`): farmers enrolled and area insured match within 1 % for 2017-18 to 2022-23.
  Claims paid differ by 1 % to 8 % (2018-19 PMFBY+RWBCIS is 0.92). Pending claims differ more.
- The answer ls16-s6-U407 says MNAIS. Its values equal the NAIS table of ls16-s7-U810. It is not in the files.

## Gaps

- Raigad is missing for 2017-18 to 2019-20 in the source of ls17-s5-U23. The PDF text has no Raigad row.
- No sum insured by district. The state file has 8 sum insured rows.
- About 100 insurance answers were not parsed. The table of each answer needs its own recipe in `get_parliament.py`.
  The recipes cover the answers with Maharashtra rows. Many Rajya Sabha answers before 2019 have flattened tables and are mostly not parsed.
- Answers in `.doc` or `.docx` form were not read (for example rs-s249-U2243 and rs-s250-U2908).
- Two tables of ls18-s4-U2800 were skipped: the OCR columns are misaligned and the header is unknown.
- Some values come from a sentence and are typed by hand. The flag says "typed from the answer".
- Values of recent years (2023-24 on) are provisional in the sources.

## How to re-run

```sh
cd ~/drought-mh/208-crop-insurance
PY=~/.venvs/drought-mh/bin/python
$PY get_pdfs.py          # Route 2: 27 PDFs, one thread, 2.5 s between requests, skips files in raw/pdf/
$PY get_state_tables.py  # review file raw/state_cells_auto.tsv (not used in the CSV)
$PY get_parliament.py    # recipes on the answer text and the PDF text -> raw/parl_rows.tsv, raw/parl_log.txt
$PY build_csv.py         # merge rows -> the two CSV files and raw/checks.txt
```

`raw/parl_log.txt` lists the district tables that miss a district. Do not edit `in/`.
To add a table: add one recipe in `get_parliament.py` with the question id, an anchor text and the column list.

## Manual steps

- Open the PMFBY dashboard in a browser and check if it works for you: `https://pmfby.gov.in/adminStatistics/graphicalDashboard`.
  If the Power BI report loads and shows district tables, copy them by hand. Do not use a login or a captcha for this work.
- Ask the Department of Agriculture (Maharashtra) or the Ministry for district tables by season (RTI, or the Lok Sabha question route).
- Read the `.doc` and `.docx` answers by hand or with LibreOffice.

## Files

`common.py` (names, units), `get_pdfs.py`, `get_state_tables.py`, `get_parliament.py`, `build_csv.py`.
`raw/` is not in git. A copy is in the bucket: `from-box/drought-mh/208-crop-insurance/raw`.
