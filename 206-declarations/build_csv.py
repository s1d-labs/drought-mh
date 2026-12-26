"""Write declarations.csv, gr_list.csv, year_summary.csv, pending_2023_candidates.csv from curated/data.py.
Checks: 36 districts of Maharashtra only, no taluka count above 358, counts as in the GR texts.
Run: ~/.venvs/drought-mh/bin/python build_csv.py"""
import csv, pathlib, sys, collections
HERE = pathlib.Path(__file__).parent
sys.path.insert(0, str(HERE / "curated"))
from data import *

TODAY = "2026-12-25"
DISTRICTS36 = {
 "Ahilyanagar","Akola","Amravati","Chhatrapati Sambhajinagar","Beed","Bhandara","Buldhana","Chandrapur","Dhule","Dharashiv","Gadchiroli","Gondia","Hingoli",
 "Jalgaon","Jalna","Kolhapur","Latur","Mumbai City","Mumbai Suburban","Nagpur","Nanded","Nandurbar","Nashik","Palghar","Parbhani","Pune","Raigad","Ratnagiri",
 "Sangli","Satara","Sindhudurg","Solapur","Thane","Wardha","Washim","Yavatmal"}
assert len(DISTRICTS36) == 36

FIELDS = ["year", "season", "gr_date", "gr_number", "department", "level", "district", "taluka", "circle", "village", "severity",
          "source_type", "source_url", "fetched_on", "note"]
rows = []
def add(**k):
    assert k["district"] in DISTRICTS36, k["district"]
    rows.append({f: k.get(f, "") for f in FIELDS} | {"fetched_on": TODAY})

# 2018: GR of 31 Oct 2018, taluka level, with severity
U2018 = GRLIST[0][4]
for d, (sev, mod) in GR2018.items():
    for sv, names in (("severe", sev), ("moderate", mod)):
        for t in names:
            add(year=2018, season="Kharif 2018", gr_date="2018-10-31", gr_number="SCY-2018/PK 89/M-7",
                department="Revenue and Forest Department", level="taluka", district=d, taluka=t, severity=sv,
                source_type="GR", source_url=U2018, note="copy of the GR on a university site")
assert sum(1 for r in rows if r["year"] == 2018) == 151
assert len({r["district"] for r in rows if r["year"] == 2018}) == 26

# 2026: GR of 25 Sep 2026 (265), then press lists of the later additions
U2026 = GRLIST[7][4]
base = set()
for d, (div, ts) in GR2026.items():
    for t in ts:
        base.add((d, t))
        add(year=2026, season="Kharif 2026", gr_date="2026-09-25", gr_number="Samiti-2026/PK 82/Madat-2",
            department="Relief and Rehabilitation Department", level="taluka", district=d, taluka=t,
            source_type="GR", source_url=U2026, note="Trigger-1; revenue division " + div)
assert len(base) == 265
def press(table, date, url, note):
    n = 0
    for d, ts in table.items():
        for t in ts:
            assert (d, t) not in base, (d, t)
            base.add((d, t)); n += 1
            add(year=2026, season="Kharif 2026", gr_date=date, gr_number="not seen", department="Relief and Rehabilitation Department",
                level="taluka", district=d, taluka=t, source_type="news", source_url=url, note=note)
    return n
assert press(ADD_14OCT2026, "2026-10-14", GRLIST[8][4], "Trigger-2 round; press list; Khanapur-Vita is one taluka (the press counts 40)") == 39
assert press(ADD_19NOV2026, "2026-11-19", GRLIST[9][4], "press list; districts added by us from the taluka names") == 6
assert press(ADD_7DEC2026, "2026-12-07", GRLIST[10][4], "press list; announced 6 Dec 2026") == 6
assert len(base) == 316

# Parliament: district lists, no taluka names
for y, season, date, names, note, qid in PARL:
    for n in names:
        add(year=y, season=season, gr_date=date, gr_number="", department="Revenue and Forest Department (as reported to Parliament)",
            level="district", district=OLD.get(n, n), source_type="Parliament", source_url="id " + qid + " in in/questions-drought-maharashtra.tsv",
            note=note + ("; old name " + n if n in OLD else ""))
assert max(collections.Counter(r["district"] for r in rows if r["year"] == 2026).values()) <= 17  # most talukas in one district
assert sum(1 for r in rows if r["year"] == 2026 and r["level"] == "taluka") <= 358

def write(name, fields, data):
    with open(HERE / name, "w", newline="") as f:
        w = csv.DictWriter(f, fields); w.writeheader(); w.writerows(data)
write("declarations.csv", FIELDS, rows)

# gr_list: curated GRs plus GRs opened from the Wayback Machine (curated/wayback_grs.csv, typed after reading the PDFs)
gl = [dict(zip(["gr_date", "gr_number", "department", "subject", "url", "how_found"], g)) for g in GRLIST]
wb = HERE / "curated" / "wayback_grs.csv"
if wb.exists():
    gl += list(csv.DictReader(open(wb)))
write("gr_list.csv", ["gr_date", "gr_number", "department", "subject", "url", "how_found"], gl)

write("pending_2023_candidates.csv", ["district", "taluka", "source_url", "note"],
      [{"district": d, "taluka": t, "source_url": "https://www.lokmat.com/mumbai/drought-in-40-taluka-announcement-to-be-made-in-two-days-see-district-wise-list-a-a719/",
        "note": "press list of 24 Oct 2023: 42 talukas found qualified before the cabinet decision; the final 40 (31 Oct 2023) were not found"}
       for d, ts in CAND2023.items() for t in ts])

# year_summary
cnt = collections.defaultdict(collections.Counter)
for r in rows: cnt[int(r["year"])][r["level"]] += 1
SUM = {
 2012: ("Parliament answers: 122 talukas (23 Aug 2012), then 125 talukas in 16 districts (Kharif), Rabi 2011-12 15 districts, 7,753 villages", "Parliament (RS answers 2012-13); GR scans in raw/ocr-needed not read", "none opened (2012 GR files on the Wayback Machine are scans, not read)"),
 2013: ("Rabi 2012-13: 9 districts, 3,905 villages (Parliament); State told NABARD of annewari in 22 districts, Jan 2013", "Parliament (RS annexure 3 May 2013)", "none opened"),
 2015: ("Kharif 2015: 21 districts, 15,747 villages (Parliament); no GR opened", "Parliament (LS annexure 26 Apr 2016)", "none found (GR of Oct 2015 not opened)"),
 2016: ("27 or 28 districts after 25 Apr 2016; 28,662 villages; Rabi 2015-16 2 districts", "Parliament (LS annexure 22 Nov 2016, RS 25 Apr 2016)", "none found"),
 2018: ("Kharif 2018: 151 talukas in 26 districts (112 severe, 39 moderate); 318 revenue circles and 4,518 villages added later (counts only)", "GR of 31 Oct 2018, SCY-2018/PK 89/M-7 (copy on a university site)", "31 Oct 2018, SCY-2018/PK 89/M-7, Revenue and Forest Department"),
 2019: ("Rabi 2018-19: 3 talukas in 2 districts declared 3 Jun 2019 (Parliament, no names); 4,518 villages on 21 Feb 2019 (news)", "Parliament (RS 19 Jul 2019); news", "none found"),
 2023: ("40 talukas in 15 districts (24 severe, 16 moderate) on 31 Oct 2023; 1,021 revenue circles drought-like. No place list found", "GR SCY-2023/PK 37/M-7 named in the 2026 GR; news", "31 Oct 2023, SCY-2023/PK 37/M-7 (named in the 2026 GR; text not found)"),
 2026: ("Kharif 2026: 265 talukas on 25 Sep (Trigger-1), 304 on 14 Oct, 310 on 19 Nov, 316 on 7 Dec", "GR of 25 Sep 2026 (265); press (51 more)", "25 Sep 2026, Samiti-2026/PK 82/Madat-2, Relief and Rehabilitation Department"),
}
write("year_summary.csv", ["year", "places_declared", "rows_in_declarations_csv", "main_gr", "source"],
      [{"year": y, "places_declared": SUM[y][0], "rows_in_declarations_csv": "; ".join(f"{k}: {v}" for k, v in cnt[y].items()) or "none",
        "main_gr": SUM[y][2], "source": SUM[y][1]} for y in sorted(SUM)])
print({y: dict(c) for y, c in cnt.items()}, len(rows))
