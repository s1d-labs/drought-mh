# drought-mh

Public data on drought in Maharashtra: scripts, result tables and notes on sources. Data as of 25 December 2026.

| Folder | Result | Status |
|---|---|---|
| `205-drought-index/` | Taluka drought index, June to November 2026: 41,033 rows, 357 talukas | Ready to check |
| `206-declarations/` | Drought declarations: 561 rows, 11 Government Resolutions | Ready to check. Some searches by date are open. |
| `207-rain/` | Daily rain by district from the IMD grid, from 2012: 52,704 rows, 36 districts | Ready to check |
| `208-crop-insurance/` | PMFBY enrolment and claims: 2,254 district rows, 402 state rows | Not reviewed |
| `209-crop-loans/` | Crop loans and overdues: scripts only, no result table | Not complete |
| `210-relief-failures/` | CAG findings on relief: 45 rows from 20 reports | Ready to check |

Each folder has its own `README.md` with the sources, the coverage and the gaps. The rows keep their source address where there is one.

## Files that are not here

These files contain, or point to, names of persons. They are not in this public copy:

- the text of the Parliament answers (`in/questions-*.tsv`) and `209-crop-loans/questions_rows_unmapped.csv`
- the list of Bombay High Court cases and its scripts (80 cases, none about drought relief)
- the list of archived pages for card 207 (`207-rain/in/archive-captures.tsv`)

The downloaded files (`raw/`) are also not here. Some scripts need these inputs, so they do not run from this copy alone.

## Pool files

`crawl.py`, `family.py`, `setup_family.py`, `scrape.json` and `tests/` are the unchanged example from the family template.
There is no drought crawler for the scrape pool yet. Do not run the setup workflow before one is written.
