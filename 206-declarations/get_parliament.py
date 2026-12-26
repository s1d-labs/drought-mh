"""Fetch the annexure files (sansad.in) of chosen Parliament answers on Maharashtra drought and save their text.
Run: ~/.venvs/drought-mh/bin/python get_parliament.py   Skips files already in raw/parliament/."""
import csv, time, re, zipfile, subprocess, pathlib, urllib.request, urllib.parse

HERE = pathlib.Path(__file__).parent
OUT = HERE / "raw" / "parliament"; OUT.mkdir(parents=True, exist_ok=True)
IDS = """rs-s226-U2953-183913 rs-s226-U2177-183033 rs-s228-S459-191455 rs-s228-S529-192149 rs-s228-U4048-192178
rs-s228-U3418-191467 rs-s234-S189-209484 rs-s236-S127-213989 rs-s237-U2259-218233 ls16-s6-S22-01.12.2015
ls16-s8-S21-26.04.2016 rs-s239-S64-222063 rs-s239-S72-222065 ls16-s10-S92-22.11.2016 ls16-s16-U1188-18.12.2018
rs-s247-U520-250941 rs-s249-U3057-258412 rs-s246-U1150-248477 rs-s247-S66-251070 rs-s249-U2230-257512""".split()

def to_text(path):
    s = path.suffix
    if s == ".docx":
        x = zipfile.ZipFile(path).read("word/document.xml").decode()
        return re.sub(r"<[^>]+>", " ", x.replace("</w:p>", "\n"))
    if s == ".pdf":
        return subprocess.run(["pdftotext", "-layout", str(path), "-"], capture_output=True, text=True).stdout
    if s in (".html", ".htm"):
        from bs4 import BeautifulSoup
        return BeautifulSoup(path.read_bytes(), "lxml").get_text("\n")
    return ""  # .doc: not read

if __name__ == "__main__":
    csv.field_size_limit(10**9)
    rows = {r["id"]: r for r in csv.DictReader(open(HERE / "in" / "questions-drought-maharashtra.tsv"), delimiter="\t")}
    for i in IDS:
        r = rows[i]; url = r["pdf"]
        if not url: print("no file", i); continue
        ext = pathlib.PurePosixPath(urllib.parse.urlparse(url).path).suffix or ".bin"
        f = OUT / (i + ext)
        if not f.exists():
            time.sleep(2)
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
            try: f.write_bytes(urllib.request.urlopen(req, timeout=60).read())
            except Exception as e: print("FAILED", i, url, type(e).__name__); continue
        t = f.with_suffix(".txt")
        if not t.exists(): t.write_text(to_text(f))
        print(i, r["date"], ext, len(t.read_text()))
