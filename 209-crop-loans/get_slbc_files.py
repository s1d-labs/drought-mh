"""Step 1 for card 209: get the SLBC Maharashtra meeting list and the agenda and minutes PDFs.

The live site (bankofmaharashtra.bank.in) did not answer from the box or from the proxies on 25 Dec 2026,
so this script reads the Wayback Machine copy (read only, it never saves a page). One thread, 2 s between requests.
Run again: files that exist in raw/ are skipped.
"""
import csv, re, sys, time, pathlib, datetime, requests
import pypdfium2 as pdfium

HERE = pathlib.Path(__file__).parent
RAW = HERE / "raw" / "slbc"
RAW.mkdir(parents=True, exist_ok=True)
UA = "Mozilla/5.0 (X11; Linux x86_64; rv:128.0) Gecko/20100101 Firefox/128.0"
LIVE_PAGE = "https://bankofmaharashtra.bank.in/slbc-meetings"
PAGE_SNAP = "20260815102946"  # newest copy of the meeting list found on 25 Dec 2026
CDX = ("https://web.archive.org/cdx/search/cdx?url=bankofmaharashtra.in/writereaddata/documentlibrary/"
       "&matchType=prefix&output=txt&fl=timestamp,original,mimetype,statuscode,length"
       "&filter=mimetype:application/pdf&filter=statuscode:200&collapse=urlkey")
S = requests.Session(); S.headers["User-Agent"] = UA
N = {"web.archive.org": 0}
last = [0.0]


def get(url, **kw):
    wait = 2.0 - (time.time() - last[0])
    if wait > 0: time.sleep(wait)
    last[0] = time.time(); N["web.archive.org"] += 1
    return S.get(url, timeout=120, **kw)


def meetings():
    f = HERE / "raw" / "slbc-meetings.html"
    if not f.exists():
        r = get(f"http://web.archive.org/web/{PAGE_SNAP}id_/{LIVE_PAGE}"); r.raise_for_status()
        f.write_bytes(r.content)
    s = f.read_text(errors="replace")
    t = s[s.find("<caption>SLBC Meetings"):]; t = t[:t.find("</table>")]
    out = []
    for r in t.split("<tr>"):
        cells = re.findall(r"<td[^>]*>(.*?)(?=<td|$)", r, re.S)
        if not cells or not re.fullmatch(r"\d{3}", re.sub(r"<[^>]+>|&nbsp;", "", cells[0]).strip()): continue
        no = re.sub(r"<[^>]+>|&nbsp;", "", cells[0]).strip()
        date = re.sub(r"<[^>]+>|&nbsp;", "", cells[1]).strip()
        for href, label in re.findall(r'<a href=([^ >]*)[^>]*>([^<]*)</a>', r):
            m = re.search(r"documentlibrary/([0-9a-f-]{36})\.pdf", href)
            if m and label in ("Agenda", "Minutes"):
                out.append(dict(meeting=no, date=date, kind=label.lower(), doc_id=m.group(1)))
    return out


def cdx_index():
    f = HERE / "raw" / "cdx_documentlibrary_in.txt"
    if not f.exists():
        r = get(CDX); r.raise_for_status(); f.write_text(r.text)
    idx = {}
    for l in f.read_text().splitlines():
        p = l.split()
        m = re.search(r"documentlibrary/([0-9a-f-]{36})\.pdf", p[1], re.I) if len(p) == 5 else None
        if m: idx.setdefault(m.group(1).lower(), []).append((p[0], p[1]))
    return idx


def valid(f):
    """True if pdfium opens the file (Wayback cuts big captures at 1 or 5 MiB)."""
    try:
        pdfium.PdfDocument(str(f)).close(); return True
    except Exception:
        return False


def best_copy(doc_id):
    """Ask the CDX for every copy of one file on both addresses and take the largest one."""
    cands = []
    for host in ("bankofmaharashtra.bank.in", "bankofmaharashtra.in"):
        r = get(f"https://web.archive.org/cdx/search/cdx?url={host}/writereaddata/documentlibrary/{doc_id}.pdf"
                "&output=txt&fl=timestamp,original,statuscode,length&filter=statuscode:200")
        for l in r.text.splitlines():
            p = l.split()
            if len(p) == 4 and p[3].isdigit(): cands.append((int(p[3]), p[0], p[1]))
    return max(cands, default=None)


def main():
    ms = meetings(); idx = cdx_index()
    assert len(ms) > 100, len(ms)
    rows, today = [], datetime.date.today().isoformat()
    for m in ms:
        name = f"{m['meeting']}_{m['kind']}_{m['doc_id']}.pdf"; f = RAW / name
        snap = max(idx.get(m["doc_id"], []), default=None)  # newest copy
        m.update(file=name, url_live=f"https://bankofmaharashtra.bank.in/writereaddata/documentlibrary/{m['doc_id']}.pdf")
        if f.exists() and valid(f):
            m["status"] = "have"
        else:
            if f.exists() or not snap:  # cut copy, or no copy in the index: look for the largest copy
                b = best_copy(m["doc_id"])
                if b: snap = (b[1], b[2])
            f.unlink(missing_ok=True)
            # not in the index: ask Wayback for the closest copy of the .bank.in address (never a save request)
            u = (f"http://web.archive.org/web/{snap[0]}id_/{snap[1]}" if snap else
                 f"http://web.archive.org/web/2id_/{m['url_live']}")
            try:
                r = get(u)
                ok = r.status_code == 200 and r.content[:5] == b"%PDF-"
                if ok: f.write_bytes(r.content); ok = valid(f)
                if not ok: f.unlink(missing_ok=True); m["status"] = "cut-or-bad"
            except requests.RequestException as e:
                r, ok = None, False
            if m.get("status") != "cut-or-bad": m["status"] = "ok" if ok else f"missing:{getattr(r, 'status_code', 'err')}"
            m["wayback_url"] = r.url if r is not None else u
        m["fetched_on"] = today; rows.append(m)
        print(m["meeting"], m["kind"], m["status"], flush=True)
    keys = ["meeting", "date", "kind", "doc_id", "file", "status", "url_live", "wayback_url", "fetched_on"]
    p = HERE / "raw" / "slbc_files.csv"
    old = {}
    if p.exists():
        old = {(r["meeting"], r["kind"]): r for r in csv.DictReader(p.open())}
    for r in rows:
        if r["status"] == "have" and (r["meeting"], r["kind"]) in old: r.update({k: old[(r["meeting"], r["kind"])].get(k, "") for k in ("wayback_url", "fetched_on")})
    with p.open("w", newline="") as fh:
        w = csv.DictWriter(fh, keys, extrasaction="ignore"); w.writeheader(); w.writerows(rows)
    print("requests to web.archive.org:", N["web.archive.org"])


if __name__ == "__main__":
    main()
