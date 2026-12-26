"""Parse the pages in raw/maharain/ -> rain_circle_daily.csv (circle) and rain_circle_district_daily.csv (district mean of circles).

Row layout of a page: Sr, District, Taluka, Circle, Normal, one column per day, Total, %Rain, Rainy days.
District and Taluka are blank on later rows of the same group: they are filled down.
"""
import calendar, csv, datetime as dt, pathlib, re
from bs4 import BeautifulSoup

HERE = pathlib.Path(__file__).parent
RAW = HERE / "raw" / "maharain"
URL = "https://maharain.maharashtra.gov.in/test/maharain/rpt_past_queries_circle_wise_daily_rain.php (form fields %s)"
RENAME = {"Ahmednagar": "Ahilyanagar", "Aurangabad": "Chhatrapati Sambhajinagar", "Osmanabad": "Dharashiv",
          "Raigadh": "Raigad", "Parabhani": "Parbhani"}


def parse(path):
    """Yield (district, taluka, circle, date, mm or None, total) for one page. Nothing for a 'No Records' page."""
    html = path.read_text(errors="replace")
    if "No Records found" in html:
        return
    soup = BeautifulSoup(html, "html.parser")
    title = soup.find("th", colspan=True).get_text()
    month_name, year = re.search(r"month of (\w+)-(\d{4})", title).groups()
    year, month = int(year), list(calendar.month_name).index(month_name)
    heads = [th.get_text(strip=True) for th in soup.find_all("tr")[1].find_all("th")]
    ndays = sum(h.isdigit() for h in heads)
    assert heads[:4] == ["Sr", "District", "Taluka", "Circle"] and ndays == calendar.monthrange(year, month)[1], (path, heads)
    district = taluka = ""
    for tr in soup.find("tbody").find_all("tr"):
        c = [td.get_text(strip=True) for td in tr.find_all("td")]
        assert len(c) == 5 + ndays + 3, (path, c)
        district, taluka = c[1] or district, c[2] or taluka
        days = c[5:5 + ndays]
        for n, v in enumerate(days, 1):
            yield district, taluka, c[3], dt.date(year, month, n), (float(v) if re.fullmatch(r"\d+(\.\d+)?", v) else None), c[5 + ndays]


if __name__ == "__main__":
    fetched = {r[0]: r[3] for r in csv.reader(open(RAW / "fetch_log.tsv"), delimiter="\t")}
    rows, empty, missing = [], 0, 0
    for p in sorted(RAW.glob("20*_*_*.html")):
        year, code, month = p.stem.split("_")
        got = list(parse(p))
        empty += not got
        for dist, tal, circle, d, mm, total in got:
            assert str(d.year) == year and d.month == int(month), p
            if mm is None:
                missing += 1
                continue
            assert 0 <= mm <= 600, (p, circle, d, mm)
            rows.append((RENAME.get(dist, dist), tal, circle, d.isoformat(), mm, URL % f"year={year}&stateCode=11&districtCode={code}&month={month}", fetched[p.name]))
    rows.sort()
    with open(HERE / "rain_circle_daily.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["district", "taluka", "circle", "date", "rain_mm", "source_url", "fetched_on"])
        w.writerows(rows)
    print(len(rows), "rows;", empty, "pages with no records;", missing, "blank day cells;", len({r[0] for r in rows}), "districts")
