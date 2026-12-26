"""Get IMD gridded daily rain (0.25 degree, 135 x 129 cells) from imdpune.gov.in. Skips files already in raw/imd_grid/.

Yearly final files (form on Griddata/Rainfall_25_Bin.html) and daily real-time files (form on
Realtimedata/Rainfall/Rain_Download.html), as a normal visitor posts them. One thread, 2.5 s between requests.
"""
import datetime as dt, pathlib, subprocess, sys, time

OUT = pathlib.Path(__file__).parent / "raw" / "imd_grid"
UA = "Mozilla/5.0 (X11; Linux x86_64; rv:128.0) Gecko/20100101 Firefox/128.0"
YEARLY = ("https://imdpune.gov.in/cmpg/Griddata/Rainfall_25_Bin.html", "https://imdpune.gov.in/cmpg/Griddata/rainfall.php", "rain")
DAILY = ("https://imdpune.gov.in/cmpg/Realtimedata/Rainfall/Rain_Download.html", "https://imdpune.gov.in/cmpg/Realtimedata/Rainfall/rain.php", "rain")
YEARS = [2012, 2013, 2015, 2016, 2018, 2019, 2023, 2025]  # 2025 only to compare final with real-time
START, END = dt.date(2026, 6, 1), dt.date(2026, 11, 30)
CHECK_DAYS = [dt.date(2025, 7, 15), dt.date(2025, 8, 15)]  # real-time days that the 2025 final file also holds


def post(form, value, dest):
    page, action, field = form
    if dest.exists():
        return
    cmd = ["curl", "-sS", "-m", "300", "-A", UA, "-e", page, "-d", f"{field}={value}", "-o", str(dest) + ".part", "-w", "%{http_code}", action]
    code = subprocess.run(cmd, capture_output=True, text=True).stdout
    part = pathlib.Path(str(dest) + ".part")
    assert code == "200" and part.stat().st_size > 50000, (value, code)  # an HTML error page is small
    part.rename(dest)
    with open(OUT / "fetch_log.tsv", "a") as f:
        f.write(f"{action}\t{value}\t{dest.name}\t{dest.stat().st_size}\t{dt.date.today()}\n")
    time.sleep(2.5)


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    for y in YEARS:
        post(YEARLY, y, OUT / f"year_{y}.grd")
    days = [START + dt.timedelta(n) for n in range((END - START).days + 1)] + CHECK_DAYS
    for d in days:
        post(DAILY, d.strftime("%d%m%Y"), OUT / f"day_{d:%Y%m%d}.grd")
    print("done", len(list(OUT.glob("*.grd"))), "files")
