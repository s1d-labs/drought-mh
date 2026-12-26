"""Step 2 for card 209: read the text of the SLBC PDFs page by page and keep the pages that matter.

A page matters if it names 8 or more districts of Maharashtra, or if it has a crop loan, KCC, NPA or overdue word.
Output: raw/slbc_text/<pdf name>.json = {"pages": N, "text_pages": M, "keep": {page: text}}.
A PDF with no text on most pages is a scan: it goes (copy) to raw/ocr-needed/ and the script does not read it again.
Run again: PDFs that already have a json file are skipped. Memory: one page at a time.
"""
import json, re, shutil, pathlib, sys
import pypdfium2 as pdfium
import pdfplumber
from districts import district_of

HERE = pathlib.Path(__file__).parent
SRC, OUT, OCR = HERE / "raw" / "slbc", HERE / "raw" / "slbc_text", HERE / "raw" / "ocr-needed"
WORDS = re.compile(r"crop loan|kisan credit|kcc|\bnpa|overdue|over due|kharif|rabi", re.I)


ROW = re.compile(r"^\W*(?:\d+\W+)?([A-Za-z][A-Za-z .'-]*?)\s+[\d(]")


def n_districts(text):
    """How many different districts start a line of this text (also lines of a turned page, which read backwards)."""
    found = set()
    for l in text.splitlines():
        l = l.strip()
        d = (ROW.match(l) and district_of(ROW.match(l).group(1))) or district_of(l) or district_of(l[::-1])
        if d: found.add(d)
    return len(found)


def page_text(pg):
    """Text of a pdfplumber page. A table turned by 90 degrees is read along its own lines (pdfminer gives it backwards)."""
    chars = pg.chars
    turned = [c for c in chars if not c["upright"]]
    if len(turned) < 0.6 * max(1, len(chars)):
        return pg.extract_text() or ""
    up = sum(1 for c in turned if c["matrix"][1] > 0) >= len(turned) / 2  # text runs upward on the page
    cs = []
    for c in turned:
        a, b = (pg.height - c["bottom"], pg.height - c["top"]) if up else (c["top"], c["bottom"])
        l = (c["x0"] + c["x1"]) / 2 if up else pg.width - (c["x0"] + c["x1"]) / 2
        cs.append((l, a, c["text"], c["size"], b))
    cs.sort()
    lines, cur = [], [cs[0]]
    for c in cs[1:]:
        if c[0] - cur[-1][0] > 3: lines.append(cur); cur = []
        cur.append(c)
    lines.append(cur)
    out = []
    for ln in lines:
        ln.sort(key=lambda c: c[1]); t, prev = "", None
        for l, a, ch, sz, b in ln:
            if prev is not None and a - prev > 0.15 * sz and ch != " " and not t.endswith(" "): t += " "
            t += ch; prev = b
        out.append(re.sub(r" +", " ", t).strip())
    return "\n".join(out)


def read(pdf):
    out = OUT / (pdf.name + ".json")
    if out.exists(): return
    doc = pdfium.PdfDocument(str(pdf)); n = len(doc)
    rough = {}
    for i in range(n):
        t = doc[i].get_textpage().get_text_range()
        rough[i + 1] = t
    doc.close()
    text_pages = sum(1 for t in rough.values() if len(t.strip()) > 80)
    keep = {}
    if text_pages >= max(1, n // 3):
        want = [p for p, t in rough.items() if n_districts(t) >= 8 or WORDS.search(t)]
        with pdfplumber.open(str(pdf)) as pl:
            for p in want:
                pg = pl.pages[p - 1]
                keep[p] = page_text(pg)
                pg.flush_cache()
    else:
        OCR.mkdir(parents=True, exist_ok=True)
        if not (OCR / pdf.name).exists(): shutil.copy(pdf, OCR / pdf.name)
    out.write_text(json.dumps({"pages": n, "text_pages": text_pages, "keep": keep}))
    print(pdf.name[:40], n, text_pages, len(keep), flush=True)


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    for pdf in sorted(SRC.glob("*.pdf")):
        try: read(pdf)
        except Exception as e: print("ERR", pdf.name, e, file=sys.stderr)
