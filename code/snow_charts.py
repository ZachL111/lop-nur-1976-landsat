"""Weekly satellite snow charts of NOAA (climate data record, Rutgers University) around the patch: a check beside Test 4, not part of its rule.

    python code/snow_charts.py fetch  fetches the file once (25 MB, no account) and keeps the four squares nearest to C (data/derived/weather/snow_charts.csv)
    python code/snow_charts.py        writes results/snow_charts.json

The charts were drawn by hand from satellite pictures, one a week, on squares of about 190 km. They cannot rule out thin snow on 22 km."""
import csv
import datetime as dt
import hashlib
import json
import sys
import urllib.request

import numpy as np

import mss

URL = "https://www.ncei.noaa.gov/data/snow-cover-extent/access/nhsce_v01r01_19661004_20261130.nc"
F, KEPT = mss.EXT / "weather/nhsce_v01r01_19661004_20261130.nc", mss.KEPT / "weather/snow_charts.csv"


def fetch():
    import h5py
    if not F.exists():
        raw = urllib.request.urlopen(urllib.request.Request(URL, headers={"User-Agent": "Mozilla/5.0"}), timeout=120).read()
        F.write_bytes(raw)
        with open(mss.ROOT / "data/manifest/downloads.tsv", "a") as f:
            f.write("\t".join([dt.datetime.now(dt.UTC).strftime("%Y-%m-%dT%H:%M:%SZ"), str(F.relative_to(mss.ROOT / "data/external")), str(len(raw)), hashlib.sha256(raw).hexdigest(), URL]) + "\n")
    with h5py.File(F) as h:
        lat, lon = h["latitude"][:], h["longitude"][:]
        lon = np.where(lon > 180, lon - 360, lon)
        units = h["time"].attrs["units"]
        units = units.decode() if isinstance(units, bytes) else str(units)
        t0 = dt.date.fromisoformat(units.split("since ")[1][:10])
        d = 111.2 * np.hypot(lat - 40.807, (lon - 89.755) * np.cos(np.radians(40.807)))
        cells = [np.unravel_index(c, lat.shape) for c in np.argsort(np.where(np.isfinite(d), d, 1e9), axis=None)[:4]]
        name = next(k for k in h if getattr(h[k], "ndim", 0) == 3)
        week = [str(t0 + dt.timedelta(days=int(v))) for v in h["time"][:]]
        snow = [h[name][:, i, j] for i, j in cells]
    KEPT.parent.mkdir(parents=True, exist_ok=True)
    with open(KEPT, "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["week", *(f"{lat[i, j]:.4f} {lon[i, j]:.4f} {d[i, j]:.3f}" for i, j in cells)])
        w.writerows([a, *(int(v[k]) for v in snow)] for k, a in enumerate(week))


def main():
    rows = list(csv.reader(open(KEPT)))
    place = [[float(v) for v in x.split()] for x in rows[0][1:]]               # latitude, longitude, km from C
    day = [dt.date.fromisoformat(r[0]) for r in rows[1:]]
    snow = np.array([[int(v) for v in r[1:]] for r in rows[1:]])
    winter = [i for i, v in enumerate(day) if dt.date(1976, 10, 1) <= v <= dt.date(1977, 4, 30)]
    # how usual is snow in the weeks of November and December in all years of the record?
    usual = [i for i, v in enumerate(day) if v.month in (11, 12)]
    out = dict(source=URL, cells=[], share_of_november_and_december_weeks_with_snow_in_the_nearest_cell_1966_to_2026=float((snow[usual, 0] == 1).mean()))
    for k, (la, lo, km) in enumerate(place):
        weeks = [str(day[i]) for i in winter if snow[i, k] == 1]
        out["cells"].append(dict(lat=la, lon=lo, km=km, weeks=len(winter), weeks_with_snow=weeks, first_with_snow=weeks[0] if weeks else None))
    weeks = [str(v) for v in day if dt.date(1976, 11, 1) <= v <= dt.date(1976, 12, 27)]
    out["weeks_from_1_november_to_27_december_1976"] = weeks
    out["snow_in_any_of_them_in_the_nearest_cell"] = any(w in out["cells"][0]["weeks_with_snow"] for w in weeks)
    (mss.ROOT / "results/snow_charts.json").write_text(json.dumps(out, indent=1))
    for c in out["cells"]:
        print(f"{c['lat']:.2f} N {c['lon']:.2f} E, {c['km']:.0f} km from C: first week with snow {c['first_with_snow']}, weeks with snow {len(c['weeks_with_snow'])} of {c['weeks']}")
    print("weeks of November and December 1976:", len(weeks), "snow in the nearest cell:", out["snow_in_any_of_them_in_the_nearest_cell"], "| usual share", round(out["share_of_november_and_december_weeks_with_snow_in_the_nearest_cell_1966_to_2026"], 3))


if __name__ == "__main__":
    fetch() if sys.argv[1:] == ["fetch"] else main()
