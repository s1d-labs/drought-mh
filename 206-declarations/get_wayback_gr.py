"""Open GR PDFs saved in the Wayback Machine (read only) for the date windows around known declarations.
Needs raw/cdx/ from get_cdx.py. Saves raw/wayback/NAME.pdf and NAME.txt (first 3 pages). Skips files already saved.
Marks drought files in raw/wayback/drought_hits.tsv. Scans without text go to raw/ocr-needed/.
Run: ~/.venvs/drought-mh/bin/python get_wayback_gr.py [label ...]"""
import json, re, sys, time, subprocess, urllib.parse, urllib.request, pathlib, glob

HERE = pathlib.Path(__file__).parent
RAW = HERE / "raw"
OUT = RAW / "wayback"; OCR = RAW / "ocr-needed"
OUT.mkdir(exist_ok=True); OCR.mkdir(exist_ok=True)
GAP = 3  # seconds between requests to web.archive.org
# label: date code ranges (first, last). File names start with the upload date.
WINDOWS = {
    "2012": [("20120815", "20120915"), ("20121015", "20121130")],
    "2013": [("20130101", "20130228")],
    "2015": [("20151001", "20151231")], "2016": [("20160415", "20160430")],
    "2018": [("20181101", "20181106"), ("20190221", "20190226")], "2019": [("20190603", "20190610")],
    "2023": [("20231031", "20231112")],
}
DROUGHT = re.compile(r"दुष्काळ|दुष्काळी|टंचाई|अवर्षण|drought|scarcity|चारा\s*छावण", re.I)

def candidates(labels):
    seen = {}
    for f in sorted(glob.glob(str(RAW / "cdx" / "Marathi-*.json"))):
        for r in json.loads(pathlib.Path(f).read_text())[1:]:
            ts, orig, mime, status = r[:4]
            name = urllib.parse.unquote(orig).rsplit("/", 1)[1]
            day = name[:8]
            if status != "200" or "pdf" not in mime: continue
            if any(lo <= day <= hi for l in labels for lo, hi in WINDOWS[l]):
                seen[name] = (ts, orig)
    return seen

def get(name, ts, orig):
    pdf = OUT / name
    if pdf.exists() or (OCR / name).exists(): return
    url = f"http://web.archive.org/web/{ts}id_/{orig}"
    for attempt in range(3):
        time.sleep(GAP * (attempt + 1))
        try:
            data = urllib.request.urlopen(url, timeout=120).read()
            assert data[:4] == b"%PDF", "not a PDF"
            pdf.write_bytes(data); return
        except Exception as e:
            print("retry", name, type(e).__name__, flush=True)
    print("FAILED", name, flush=True)

def text(name):
    pdf = OUT / name
    if not pdf.exists(): return ""
    txt = pdf.with_suffix(".txt")
    if not txt.exists():
        subprocess.run(["pdftotext", "-l", "3", "-layout", str(pdf), str(txt)], check=False)
    return txt.read_text(errors="ignore") if txt.exists() else ""

if __name__ == "__main__":
    labels = sys.argv[1:] or list(WINDOWS)
    cand = candidates(labels)
    print(len(cand), "candidate files", flush=True)
    hits = OUT / "drought_hits.tsv"
    done = set(l.split("\t")[0] for l in hits.read_text().splitlines()) if hits.exists() else set()
    for name, (ts, orig) in sorted(cand.items()):
        if name in done: continue
        get(name, ts, orig)
        t = text(name)
        if (OUT / name).exists() and len(t.strip()) < 50:  # scan without text layer
            (OUT / name).rename(OCR / name); (OUT / name).with_suffix(".txt").unlink(missing_ok=True)
            t = ""
        flag = "drought" if DROUGHT.search(t) else "-"
        with hits.open("a") as h: h.write(f"{name}\t{ts}\t{flag}\t{orig}\n")
        if flag == "drought": print("HIT", name, flush=True)
