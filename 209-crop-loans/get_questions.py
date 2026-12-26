"""Step 4 for card 209: Maharashtra rows from the Parliament answers in in/questions-maharashtra.tsv.

Two outputs, both in raw/ (the merge script get_merge.py reads them):
  raw/questions_items.csv   rows in the final layout, from tables whose columns were checked by hand (CURATED below)
  questions_rows_unmapped.csv  every other table row that starts with Maharashtra in an answer about crop loans, KCC,
                            overdues or NPAs, with the lines above it (for a person to read; no item is guessed)
No site is called. The pdf column of the input gives the source address of each answer.
"""
import csv, re, pathlib, datetime
import pandas as pd
from districts import district_of

HERE = pathlib.Path(__file__).parent
TODAY = datetime.date.today().isoformat()
Q = pd.read_csv(HERE / "in" / "questions-maharashtra.tsv", sep="\t").fillna("").set_index("id", drop=False)
FIELDS = ["district", "year", "season", "quarter", "bank_group", "item", "value", "unit", "source_doc", "page",
          "source_url", "fetched_on", "scope", "as_on", "flag"]
RELEVANT = re.compile(r"crop loan|kisan credit|\bKCC|overdue|\bNPA|non.performing|agricultur\w+ (credit|loan|advance)|"
                      r"short.term|disburs|ground level|production credit", re.I)


def nums(cells):
    """Numbers in the cells of one table row, in order. '52,22,969 11,826.91' gives two numbers."""
    out = []
    for c in cells:
        for t in re.findall(r"-?\d[\d,]*\.?\d*(?:e[+-]?\d+)?", c.replace(" ", " ")):
            try: out.append(float(t.replace(",", "")))
            except ValueError: pass
    return out


def mh_rows(qid):
    """All table lines of an answer whose state cell is Maharashtra: (line index, cells after the name)."""
    out = []
    for k, l in enumerate(Q.loc[qid, "answer"].split("\n")):
        m = re.match(r"^\s*\|\s*(?:\d+\s*\|\s*)?(Maharashtra|Maharastra)\s*\|(.*)$", l, re.I)
        if m: out.append((k, [c.strip() for c in m.group(2).split("|")], l))
    return out


def row(qid, n=0):
    return nums(mh_rows(qid)[n][1])


def src(qid): return Q.loc[qid, "pdf"]


ITEMS = []


def add(qid, district, year, item, value, unit, bank_group, scope="", season="", quarter="", as_on="", flag=""):
    ITEMS.append(dict(district=district, year=year, season=season, quarter=quarter, bank_group=bank_group, item=item,
                      value=value, unit=unit, source_doc=qid, page="", source_url=src(qid), fetched_on=TODAY,
                      scope=scope, as_on=as_on, flag=flag))


def curated():
    ST = "Maharashtra"
    # KCC of cooperative banks and RRBs, operative cards and amount outstanding, Rs crore, year end
    q = "ls16-s13-U1164-22.12.2017"; v = row(q)
    assert len(v) == 12, v
    for i, y in enumerate(["2012-13", "2013-14", "2014-15", "2015-16", "2016-17", "2017-18"]):
        fl = "up to Sept 2017 (part year)" if y == "2017-18" else ""
        add(q, ST, y, "kcc_accounts", v[2 * i], "number", "Cooperative banks and RRBs", "operative KCC", flag=fl)
        add(q, ST, y, "kcc_outstanding", v[2 * i + 1], "Rs crore", "Cooperative banks and RRBs", "amount outstanding", flag=fl)
    q = "ls16-s16-U2833-28.12.2018"; v = row(q, 0)
    assert len(v) == 6 and v[0] == 5470624, v
    for i, y in enumerate(["2015-16", "2016-17", "2017-18"]):
        add(q, ST, y, "kcc_accounts", v[2 * i], "number", "Cooperative banks and RRBs", "operative KCC")
        add(q, ST, y, "kcc_outstanding", v[2 * i + 1], "Rs crore", "Cooperative banks and RRBs", "amount outstanding")
    q = "ls16-s7-U508-26.02.2016"; v = row(q, 1)
    assert len(v) == 6 and v[4] == 5447601, v
    for g, a, b in (("Cooperative banks", 0, 1), ("Regional Rural Banks", 2, 3), ("Cooperative banks and RRBs", 4, 5)):
        add(q, ST, "2015-16", "kcc_accounts", v[a], "number", g, "cards issued, live KCC", quarter="Q3", as_on="2015-11-30")
        add(q, ST, "2015-16", "kcc_outstanding", v[b], "Rs crore", g, "amount outstanding", quarter="Q3", as_on="2015-11-30")
    # KCC of commercial banks: operative KCC and amount outstanding in Rs lakh (USQ 1664 states the unit)
    q = "ls16-s14-U2501-09.03.2018"; v = row(q)
    assert len(v) == 6 and v[2] == 2462070, v
    for i, y in enumerate(["2014-15", "2015-16", "2016-17"]):
        fl = "year inferred: the last two pairs match USQ 2503 (2015-16 and 2016-17)" if i == 0 else ""
        add(q, ST, y, "kcc_accounts", v[2 * i], "number", "Commercial banks", "operative KCC", flag=fl)
        add(q, ST, y, "kcc_outstanding", v[2 * i + 1], "Rs lakh", "Commercial banks", "amount outstanding", flag=fl)
    # agriculture credit: all agencies (NABARD), total agriculture, not only crop loans
    q = "ls16-s16-U888-14.12.2018"; v = row(q, 0); assert v == [81335.0], v
    add(q, ST, "2018-19", "target", v[0], "Rs crore", "All agencies", "total agriculture credit target")
    v = row(q, 1); assert v[0] == 5146646, v
    add(q, ST, "2017-18", "accounts", v[0], "number", "All agencies", "total agriculture credit disbursed (provisional)")
    add(q, ST, "2017-18", "disbursed", v[1], "Rs lakh", "All agencies", "total agriculture credit disbursed (provisional)")
    q = "ls16-s16-U1987-21.12.2018"; v = row(q)
    assert v[:2] == [1715000.0, 1188537.43], v
    add(q, ST, "2017-18", "target", v[0], "Rs lakh", "Cooperative banks", "agriculture credit target (provisional)")
    add(q, ST, "2017-18", "disbursed", v[1], "Rs lakh", "Cooperative banks", "agriculture credit disbursed (provisional)")
    q = "ls16-s16-U4480-08.01.2019"; v = row(q); assert v == [161169.02], v
    add(q, ST, "2017-18", "outstanding", v[0], "Rs crore", "All banks", "agriculture credit outstanding", as_on="2018-03-31",
        flag="provisional")
    # Ground level credit: production credit (crop loan) by agency, Rs lakh, 2008-09 to 2014-15
    q = "ls16-s11-U3057-21.03.2017"; rows = mh_rows(q)
    assert len(rows) == 7, len(rows)
    for (k, cells, line), y in zip(rows, ["2008-09", "2009-10", "2010-11", "2011-12", "2012-13", "2013-14", "2014-15"]):
        v = nums(cells)
        if len(v) == 12 and v[3] == 0 and v[5] == 0: v = v[:3] + [v[4]] + v[6:]  # stray zeros of the 2014-15 print
        if len(v) == 10:  # cooperative (prod, inv, total), RRB (prod, inv, total), PSB, private, commercial, total
            coop, rrb, tot = v[0], v[3], v[9]
            fl = "" if abs(v[2] + v[5] + v[8] - v[9]) < 2 and abs(v[0] + v[1] - v[2]) < 2 else "agency totals do not add"
            grp = "All agencies"
        elif len(v) == 7:  # coop (prod, inv, total), RRB (prod, inv, total), total
            coop, rrb, tot = v[0], v[3], v[6]
            fl = "" if abs(v[2] + v[5] - v[6]) < 2 and abs(v[0] + v[1] - v[2]) < 2 else "agency totals do not add"
            grp = "Cooperative banks and RRBs"
        else:
            add(q, ST, y, "disbursed", "", "Rs lakh", "All agencies", "row not read", flag=f"{len(v)} numbers: {v}")
            continue
        add(q, ST, y, "disbursed", coop, "Rs lakh", "Cooperative banks", "production credit (crop loan)", flag=fl)
        add(q, ST, y, "disbursed", rrb, "Rs lakh", "Regional Rural Banks", "production credit (crop loan)", flag=fl)
        add(q, ST, y, "disbursed", tot, "Rs lakh", grp, "total agriculture credit (production and investment)", flag=fl)
    dccb()


def dccb():
    """District central cooperative banks: gross NPA by bank (all loans of the bank, not only agriculture), Rs lakh."""
    q = "ls16-s14-U180-02.02.2018"; a = Q.loc[q, "answer"]
    marks = [(m.start(), m.group(1)) for m in re.finditer(r"ANNEXURE (IV|V|III|II|I)\b", a)]
    year_of = {"I": ("2012-13", ""), "II": ("2013-14", ""), "III": ("2014-15", ""), "IV": ("2015-16", ""),
               "V": ("2016-17", "the heading in the source says 2015-16 like Annexure IV; Annexure V is probably 2016-17")}
    pos = 0
    for line in a.split("\n"):
        pos_line = pos; pos += len(line) + 1
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if not line.startswith("|") or not any(c.lower() == "maharashtra" for c in cells): continue
        names = [c for c in cells if re.fullmatch(r"[A-Za-z][A-Za-z &.,'()-]*", c) and c.lower() != "maharashtra"]
        vals = [c for c in cells if re.fullmatch(r"[\d.,]+", c) and "." in c or re.fullmatch(r"\d{4,}", c)]
        if not names or not vals or re.search(r"(?i)total", names[0]): continue
        ann = [x for p, x in marks if p <= pos_line][-1]
        name = re.sub(r"(?i)^the |district central co.?\s*operative\s*bank.*$", "", names[0]).strip()
        d = district_of(re.split(r"&| and ", name, flags=re.I)[0])
        assert d, name
        year, fl = year_of[ann]
        if re.search(r"&| and ", name, re.I): fl = (fl + "; " if fl else "") + "one bank for Dhule and Nandurbar"
        if d == "Mumbai City": fl = (fl + "; " if fl else "") + "the Mumbai bank, not split by city and suburban"
        add(q, d, year, "npa", float(vals[-1].replace(",", "")), "Rs lakh", "District central cooperative banks",
            "gross NPA of the bank, all loans", flag=fl)


def all_rows():
    out = []
    for qid, r in Q.iterrows():
        text = r.question + " " + r.subject
        if not RELEVANT.search(text + " " + r.answer[:3000]): continue
        lines = r.answer.split("\n")
        for k, l in enumerate(lines):
            m = re.match(r"^\W*(?:\d+\W+)?(Maharashtra|Maharastra|MAHARASHTRA)\W+(.*\d.*)$", l)
            if not m or len(nums([m.group(2)])) < 1: continue
            above = " / ".join(x.strip()[:160] for x in lines[max(0, k - 12):k] if x.strip() and not re.match(r"^\|[-| ]+\|?$", x.strip()))[-420:]
            out.append(dict(id=qid, house=r.house, date=r.date, ministry=r.ministry, subject=r.subject,
                            lines_above=above, row=l.strip()[:400], pdf=r.pdf))
    return out


if __name__ == "__main__":
    curated()
    states = {i["district"] for i in ITEMS}
    assert all(i["district"] == "Maharashtra" or district_of(i["district"]) for i in ITEMS)
    with open(HERE / "raw" / "questions_items.csv", "w", newline="") as f:
        w = csv.DictWriter(f, FIELDS); w.writeheader(); w.writerows(ITEMS)
    rows = all_rows()
    with open(HERE / "questions_rows_unmapped.csv", "w", newline="") as f:
        w = csv.DictWriter(f, ["id", "house", "date", "ministry", "subject", "lines_above", "row", "pdf"])
        w.writeheader(); w.writerows(rows)
    print(len(ITEMS), "curated items;", len(rows), "other rows from", len({r['id'] for r in rows}), "answers")
