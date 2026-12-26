# 210 Relief failures: CAG findings and Bombay High Court cases

## Status (25 Dec 2026, work stopped early)

Done:
- `cag_findings.csv`: 45 findings from 20 CAG reports on Maharashtra. Each has report, year, part, paragraph and PDF page, summary of 25 words or fewer.
- Bombay High Court: 80 cases were checked. 71 orders were read. For 9 orders only the case title was available. The case list and its scripts are not in this public copy.
- Result for the court cases: 0 of 80 are about drought relief. The matches are word matches only. Examples: an office called "Special Land Acquisition Officer, Scarcity", trusts named "Relief Fund". One case is a city water tanker tender.
- Scripts: `get_cag_text.py`, `get_cag_hits.py`, `get_cag_urls.py`, `get_cag_findings.py`, `cag_rows.py`.

Open:
- 3 CAG rows (MGNREGS report, report-124883) have no PDF address. Run `get_cag_urls.py` again to find it.
- The full README (patterns, sources, gaps) is not written.
- The CAG search used English words only. Marathi chapters and crop insurance claims are not checked.

## Run again
Use `~/.venvs/drought-mh/bin/python`. Order: `get_cag_text.py`, `get_cag_hits.py`, `get_cag_urls.py`, `get_cag_findings.py`.
