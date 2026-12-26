"""Daily district rain from the IMD 0.25 degree grid files in raw/imd_grid/ -> rain_district_daily.csv.

District mean = mean of the grid cells weighted by the area where the cell box overlaps the district polygon
(today's 36 districts, LGD boundaries). Cells without data (-999) are left out. Reads one year at a time.
"""
import csv, datetime as dt, pathlib
import numpy as np, pyarrow.parquet as pq, shapely
from shapely import box

HERE = pathlib.Path(__file__).parent
GRID = HERE / "raw" / "imd_grid"
NX, NY, X0, Y0, STEP = 135, 129, 66.5, 6.5, 0.25
NEW_NAME = {"Ahmednagar": "Ahilyanagar", "Aurangabad": "Chhatrapati Sambhajinagar", "Osmanabad": "Dharashiv"}
YEAR_URL = "https://imdpune.gov.in/cmpg/Griddata/rainfall.php (form field rain=%d)"
DAY_URL = "https://imdpune.gov.in/cmpg/Realtimedata/Rainfall/rain.php (form field rain=%s)"
YEARS = [2012, 2013, 2015, 2016, 2018, 2019, 2023]
OUT = HERE / "rain_district_daily.csv"


def districts():
    t = pq.read_table(HERE / "raw/boundaries/LGD_Districts.parquet", columns=["dtname", "stname", "geometry"]).to_pandas()
    t = t[t.stname.str.upper() == "MAHARASHTRA"]
    assert len(t) == 36, len(t)
    return [(NEW_NAME.get(n, n), shapely.from_wkb(g)) for n, g in zip(t.dtname, t.geometry)]


def weights(dists):
    """W[district, y, x] = overlap area of the cell box with the district polygon."""
    W = np.zeros((len(dists), NY, NX))
    for k, (_, poly) in enumerate(dists):
        x0, y0, x1, y1 = poly.bounds
        for j in range(max(0, int((y0 - Y0) / STEP) - 1), min(NY, int((y1 - Y0) / STEP) + 2)):
            for i in range(max(0, int((x0 - X0) / STEP) - 1), min(NX, int((x1 - X0) / STEP) + 2)):
                cx, cy = X0 + i * STEP, Y0 + j * STEP
                W[k, j, i] = poly.intersection(box(cx - STEP / 2, cy - STEP / 2, cx + STEP / 2, cy + STEP / 2)).area
    return W


def district_means(W, field):
    """field: (days, NY, NX), -999 = no data. Returns (days, districts); NaN if under half the district has data."""
    valid = field >= 0
    f = np.where(valid, field, 0.0)
    num = np.einsum("kyx,dyx->dk", W, f)
    den = np.einsum("kyx,dyx->dk", W, valid.astype(float))
    out = np.where(den >= 0.5 * W.sum(axis=(1, 2)), num / np.where(den == 0, 1, den), np.nan)
    return out


def log_dates():
    """File name -> date it was fetched, from the fetch log."""
    return {r[2]: r[4] for r in csv.reader(open(GRID / "fetch_log.tsv"), delimiter="\t")}


if __name__ == "__main__":
    dists = districts()
    W = weights(dists)
    assert (W.sum(axis=(1, 2)) > 0).all()
    fetched = log_dates()
    rows = []  # (district, date, rain, url, fetched_on)

    def add(dates, means, url_of, name_of):
        for n, d in enumerate(dates):
            for k, (name, _) in enumerate(dists):
                rows.append((name, d.isoformat(), means[n, k], url_of(d), fetched[name_of(d)]))

    for y in YEARS:
        a = np.fromfile(GRID / f"year_{y}.grd", "<f4")
        ndays = 366 if y % 4 == 0 else 365
        assert a.size == ndays * NY * NX, (y, a.size)
        m = district_means(W, a.reshape(ndays, NY, NX))
        jun1 = dt.date(y, 6, 1).timetuple().tm_yday - 1
        nov30 = dt.date(y, 11, 30).timetuple().tm_yday
        dates = [dt.date(y, 1, 1) + dt.timedelta(n) for n in range(jun1, nov30)]
        add(dates, m[jun1:nov30], lambda d: YEAR_URL % d.year, lambda d: f"year_{d.year}.grd")
    d = dt.date(2026, 6, 1)
    while d <= dt.date(2026, 11, 30):
        a = np.fromfile(GRID / f"day_{d:%Y%m%d}.grd", "<f4")
        assert a.size == NY * NX, d
        add([d], district_means(W, a.reshape(1, NY, NX)), lambda d: DAY_URL % d.strftime("%d%m%Y"), lambda d: f"day_{d:%Y%m%d}.grd")
        d += dt.timedelta(1)

    vals = np.array([r[2] for r in rows])
    assert not np.isnan(vals).any(), "district without grid data"
    assert vals.min() >= 0 and vals.max() <= 600, (vals.min(), vals.max())
    with open(OUT, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["district", "date", "rain_mm", "source", "source_url", "fetched_on"])
        for name, ds, v, url, fo in rows:
            w.writerow([name, ds, f"{v:.2f}", "imd_grid", url, fo])
    # every district has every day of June to November in each year
    per = {}
    for name, ds, *_ in rows:
        per.setdefault((name, ds[:4]), set()).add(ds)
    assert all(len(s) == 183 for s in per.values()) and len(per) == 36 * (len(YEARS) + 1)
    print(len(rows), "rows; max mm", vals.max())
