"""Step 3 for card 209: find the district tables in the page texts of get_slbc_text.py.

Output raw/slbc_district_tables.csv, one row per district row of a table page with 20 or more districts:
  doc, page, header (the lines above the first district row), district, values (all numbers of the row, as printed)
and raw/slbc_total_rows.csv with the total line of each table page (the state total as printed).
It reads no PDF and sends no request. Run again after get_slbc_text.py has read new PDFs.
"""
import csv, json, re, pathlib
from districts import district_of

HERE = pathlib.Path(__file__).parent
TXT = HERE / "raw" / "slbc_text"
ISNUM = re.compile(r"-?\d[\d,]*\.?\d*%?|-{1,2}|NA|Nil", re.I)


def split_row(l):
    """(serial or None, name, [number tokens]) if the line is name then numbers, else None."""
    t = l.split()
    if t and re.fullmatch(r"\d{1,3}[.)]?", t[0]) and len(t) > 1 and not ISNUM.fullmatch(t[1]): t = t[1:]
    i = 0
    while i < len(t) and re.fullmatch(r"[A-Za-z][A-Za-z.'&-]*", t[i]): i += 1
    if i == 0 or i == len(t) or not all(ISNUM.fullmatch(x) for x in t[i:]): return None
    return " ".join(t[:i]), t[i:]


def num(t):
    t = t.replace(",", "").rstrip("%")
    try: return float(t)
    except ValueError: return None


def parse_page(text):
    """Return (header lines, district rows [(district, [numbers])], total rows)."""
    rows, header, tot, prev = [], [], [], ""
    for l in (x.strip() for x in text.splitlines() if x.strip()):
        sr = split_row(l)
        d = district_of(sr[0]) if sr else None
        if d:
            rows.append((d, [num(t) for t in sr[1]]))
        elif re.fullmatch(r"\d{1,3}\W+(?:[\d,.%]+\s*)+", l) and re.fullmatch(r"(?i)chhatrapati", prev):
            rows.append(("Chhatrapati Sambhajinagar", [num(t) for t in l.split()[1:]]))  # name split over two lines
        elif not rows:
            header.append(l)
        elif sr and re.fullmatch(r"(?i)(grand total|total|sub total|state total|maharashtra|maharashtra state|state)", sr[0]):
            tot.append([num(x) for x in sr[1]])
        prev = l
    return header, rows, tot


def main():
    out, tots = [], []
    for f in sorted(TXT.glob("*.json")):
        d = json.loads(f.read_text()); doc = f.name[:-5]
        for p, text in d["keep"].items():
            header, rows, tot = parse_page(text)
            if len({r[0] for r in rows}) < 20: continue
            h = " / ".join(header[-12:])[:700]
            for dist, vals in rows:
                out.append(dict(doc=doc, page=p, header=h, district=dist, values=json.dumps(vals)))
            for t in tot:
                tots.append(dict(doc=doc, page=p, header=h, values=json.dumps(t)))
    with open(HERE / "raw" / "slbc_district_tables.csv", "w", newline="") as fh:
        w = csv.DictWriter(fh, ["doc", "page", "header", "district", "values"]); w.writeheader(); w.writerows(out)
    with open(HERE / "raw" / "slbc_total_rows.csv", "w", newline="") as fh:
        w = csv.DictWriter(fh, ["doc", "page", "header", "values"]); w.writeheader(); w.writerows(tots)
    print(len(out), "district rows,", len({(r['doc'], r['page']) for r in out}), "table pages")


if __name__ == "__main__":
    main()
