"""Fortnightly taluka drought indicators for Maharashtra from the VEDAS Krishi-DSS dashboard (card #205).

Uses only the calls the dashboard page makes itself (geoentity-services API, one call per indicator and date
for the whole state, block = taluka level). One thread, 2.5 s between requests. Files already in raw/vedas/ are skipped.
Run: ~/.venvs/drought-mh/bin/python get_vedas.py
"""
import csv, datetime as dt, json, re, time, urllib.parse, urllib.request
from pathlib import Path

HERE = Path(__file__).parent
RAW = HERE / "raw" / "vedas"
API = "https://vedas.sac.gov.in/geoentity-services/api/geoentity-sources/20/"  # source 20 = Block (taluka)
PREFIX = "C91S20D"  # Maharashtra, from the dashboard's states.js
HDR = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0 Safari/537.36",
       "Referer": "https://vedas.sac.gov.in/vapps/krishi_dss/dashboard/"}
IST = dt.timezone(dt.timedelta(hours=5.5))
RENAME = {"AHMEDNAGAR": "Ahilyanagar", "RAIGARH": "Raigad", "MUMBAI": "Mumbai City"}  # portal name -> name in use today
LIMITS = {"vci": (0, 100), "mai": (0, 10), "rzsm": (-999, 999), "rfdev": (-101, 9999), "ndvi": (-0.2, 1.1), "mm": (0, 9999)}
SEASON = "20260601"  # monsoon season start, as the dashboard sends it


def get(name, path, **q):
    """Download once; return the parsed JSON. Skips a file that is already in raw/vedas/."""
    f = RAW / (re.sub(r"[^\w.-]", "_", name) + ".json")
    url = API + path + "?" + urllib.parse.urlencode(q)
    if not f.exists():
        time.sleep(2.5)
        with urllib.request.urlopen(urllib.request.Request(url, headers=HDR), timeout=90) as r:
            f.write_bytes(r.read())
        with open(RAW / "requests.log", "a") as lg:
            lg.write(f"{dt.datetime.now(dt.timezone.utc):%Y-%m-%d %H:%M:%S} {url}\n")
    return json.load(open(f)), url, dt.datetime.fromtimestamp(f.stat().st_mtime, dt.timezone.utc).date().isoformat()


def days(ts):
    return {dt.datetime.fromtimestamp(t, IST).date(): t for t in ts}


def fortnights():
    out = []
    for m in range(6, 12):
        last = (dt.date(2026, m + 1, 1) - dt.timedelta(1)).day if m < 12 else 31
        out += [(dt.date(2026, m, 1), dt.date(2026, m, 15)), (dt.date(2026, m, 16), dt.date(2026, m, last))]
    return out


def klass(kind, v):
    if v is None:
        return "No Data"
    if kind == "vci":
        return "Severe" if v < 40 else "Moderate" if v < 60 else "Normal"
    if kind == "mai":
        return "Severe" if v < 0.5 else "Moderate" if v < 0.75 else "Normal"
    if kind == "rzsm":
        return "Severe" if v < -30 else "Moderate" if v < -10 else "Normal"
    if kind == "rfdev":
        return ("No Rain" if v <= -100 else "Large Deficient" if v <= -60 else "Deficient" if v <= -20
                else "Normal" if v <= 19.999 else "Excess" if v <= 59.999 else "Large Excess")
    return ""


def main():
    ts_a = get("ts_20_76", "params/timestamps", params="20;76", from_time=1665503800, suppress_geom=1)[0]
    ts_b = get("ts_49_90_98", "params/timestamps", params="49;90;98", from_time=1665503800, suppress_geom=1)[0]
    ndvi = days(ts_a["20"])  # 16-day MODIS composites; the dashboard labels each one 1st or 16th by its start day
    ndvi_by_label = {dt.date(d.year, d.month, 1 if d.day < 16 else 16): t for d, t in ndvi.items()}
    mai, rzsm, rain, weekly = days(ts_b["49"]), days(ts_b["90"]), days(ts_b["98"]), sorted(days(ts_a["76"]))
    jobs = []  # (indicator, kind, fortnight, name, path, query, convert)
    ident = lambda x: x
    for s, e in fortnights():
        d = f"{s:%Y%m%d}"
        if s in ndvi_by_label:
            t = ndvi_by_label[s]
            jobs.append(("NDVI_crop_mask", "ndvi", s, e, f"20_20_{t}", "params/values",
                         dict(prefix=PREFIX, params=20, from_time=t, to_time=t, suppress_geom=1),
                         lambda x: None if x["value"]["mean"] is None else round(x["value"]["mean"] / 250, 4)))
            jobs.append(("VCI_NDVI", "vci", s, e, f"20_50012_{d}", "otf-params/50012/values",
                         dict(prefix=PREFIX, args=d, suppress_geom=1), ident))
        if s in mai:
            jobs.append(("MAI", "mai", s, e, f"20_50035_{d}", "otf-params/50035/values", dict(prefix=PREFIX, args=d, suppress_geom=1), ident))
        if s in rzsm:
            jobs.append(("RZSM_deviation", "rzsm", s, e, f"20_50056_{d}", "otf-params/50056/values", dict(prefix=PREFIX, args=d, suppress_geom=1), ident))
        if e.month < 10:  # the dashboard offers these only in the monsoon season (1 Jun to 30 Sep)
            if e in rain:
                a = f"{e:%Y%m%d};{SEASON}"
                jobs.append(("RF_deviation_cumulative", "rfdev", s, e, f"20_50065_{a}", "otf-params/50065/values", dict(prefix=PREFIX, args=a, suppress_geom=1), ident))
            w = max(x for x in weekly if x <= e)
            for k in ("spi", "rf"):
                for n in ("2W", "3W", "4W"):
                    a = f"{k};{w:%Y%m%d};{n};{w:%Y%m%d};IMD;;{SEASON}"
                    jobs.append((f"Trigger1_{k.upper()}_drySpell_{n}", "trig", s, e, f"20_50059_{a}", "otf-params/50059/values",
                                 dict(prefix=PREFIX, args=a, suppress_geom=1), ident))
    rows, seen = [], {}
    for ind, kind, s, e, name, path, q, conv in jobs:
        j, url, on = get(name, path, **q)
        assert 300 <= len(j) <= 358, (name, len(j))  # MAI can leave out some talukas
        assert len({v["parent_name"] for v in j.values()}) == 36, name
        n = 0
        for v in j.values():
            pv = list(v["param_values"].values())
            x = list(pv[0].values())[0] if pv and pv[0] else None
            if kind == "rfdev":  # one call gives deviation %, actual mm and normal mm
                m = x["value"] if x else {}
                outs = [(ind, "rfdev", m.get("mean")), ("RF_cumulative_actual_mm", "mm", m.get("Actual")), ("RF_cumulative_normal_mm", "mm", m.get("Average"))]
            else:
                outs = [(ind, kind, conv(x) if isinstance(x, dict) else x)]
            for ind2, k2, x in outs:
                if k2 in LIMITS and x is not None:
                    assert LIMITS[k2][0] <= x <= LIMITS[k2][1], (name, x)
                if k2 == "trig":
                    assert x in ("Yes", "No", None), (name, x)
                n += x is not None
                d = RENAME.get(v["parent_name"], v["parent_name"].title())
                rows.append([d, v["name"].title(), s, e, ind2, "" if x is None else x, x if k2 == "trig" and x else klass(k2, x), url, on])
        seen[ind] = seen.get(ind, 0) + 1
        print(f"{ind} {s}: {len(j)} talukas, {n} with a value")
    assert len({r[0] for r in rows}) == 36
    with open(HERE / "drought_index.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow("district taluka fortnight_start fortnight_end indicator value class source_url fetched_on".split())
        w.writerows(rows)
    print(len(rows), "rows;", "fortnights per indicator:", seen)


if __name__ == "__main__":
    main()
