"""List GR PDFs saved in the Wayback Machine for chosen months (read only CDX index).
Run: ~/.venvs/drought-mh/bin/python get_cdx.py   Skips months already in raw/cdx/."""
import json, time, urllib.parse, urllib.request, pathlib, sys

RAW = pathlib.Path(__file__).parent / "raw" / "cdx"
BASE = "gr.maharashtra.gov.in/Site/Upload/Government%20Resolutions/"
# months around the known declarations (see README)
MONTHS = ["201208", "201209", "201210", "201211", "201301", "201302", "201510", "201511", "201512", "201603", "201604",
          "201810", "201811", "201902", "201905", "201906", "202310", "202311", "202610", "202609", "202611", "202612"]
GAP = 3  # seconds between requests

def fetch(folder, ym):
    out = RAW / f"{folder}-{ym}.json"
    if out.exists():
        return
    url = ("http://web.archive.org/cdx/search/cdx?url=" + BASE + folder + "/" + ym
           + "&matchType=prefix&output=json&fl=timestamp,original,mimetype,statuscode,length"
           "&collapse=urlkey&limit=20000")
    for attempt in range(4):
        time.sleep(GAP * (attempt + 1))
        try:
            body = urllib.request.urlopen(url, timeout=120).read().decode()
            rows = json.loads(body) if body.strip() else [[]]
            out.write_text(json.dumps(rows))
            print(folder, ym, len(rows) - 1, flush=True)
            return
        except Exception as e:
            print("retry", folder, ym, type(e).__name__, flush=True)
    print("FAILED", folder, ym, flush=True)

if __name__ == "__main__":
    for ym in MONTHS:
        for folder in ("Marathi",):
            fetch(folder, ym)
    # a few asserts: file names start with the month asked for
    for f in RAW.glob("*.json"):
        ym = f.stem.split("-")[1]
        for r in json.loads(f.read_text())[1:]:
            assert urllib.parse.unquote(r[1]).rsplit("/", 1)[1].startswith(ym), (f, r)
