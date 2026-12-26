"""Get daily rain by revenue circle from maharain.maharashtra.gov.in ("Previous Year Rain" > Circle Wise > Daily Rain).

One POST per year, district and month, as the page's own form sends it. One thread, 3 s between requests.
Skips files already in raw/maharain/. The site sends an incomplete certificate chain, so curl runs with -k
for this one host (public pages, nothing secret is sent).
"""
import datetime as dt, pathlib, subprocess, time

OUT = pathlib.Path(__file__).parent / "raw" / "maharain"
BASE = "https://maharain.maharashtra.gov.in/test/maharain/"
UA = "Mozilla/5.0 (X11; Linux x86_64; rv:128.0) Gecko/20100101 Firefox/128.0"
YEARS = [2012, 2013, 2015, 2016, 2018, 2019, 2023]
DISTRICT_CODES = range(2, 36)  # the 34 districts in the page's list (no Mumbai City or Mumbai Suburban)
MONTHS = range(6, 12)  # June to November


def fetch(year, code, month):
    dest = OUT / f"{year}_{code}_{month}.html"
    if dest.exists():
        return
    form = f"year={year}&stateCode=11&districtCode={code}&month={month}"
    cmd = ["curl", "-k", "-sS", "-m", "120", "-A", UA, "-e", BASE + "past_queries_circle_wise_daily_rain.php", "-d", form,
           "-o", str(dest) + ".part", "-w", "%{http_code}", BASE + "rpt_past_queries_circle_wise_daily_rain.php"]
    code_http = subprocess.run(cmd, capture_output=True, text=True).stdout
    assert code_http == "200", (form, code_http)
    pathlib.Path(str(dest) + ".part").rename(dest)
    with open(OUT / "fetch_log.tsv", "a") as f:
        f.write(f"{dest.name}\t{form}\t{dest.stat().st_size}\t{dt.date.today()}\n")
    time.sleep(3)


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    for y in YEARS:
        for c in DISTRICT_CODES:
            for m in MONTHS:
                fetch(y, c, m)
    print("done", len(list(OUT.glob("20*.html"))), "files")
