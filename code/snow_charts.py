"""Weekly satellite snow charts of NOAA (climate data record, Rutgers University) around the patch: a check beside Test 4, not part of its rule.

    python code/snow_charts.py        fetches the file once (25 MB, no account), writes results/snow_charts.json

The charts were drawn by hand from satellite pictures, one a week, on squares of about 190 km. They cannot rule out thin snow on 22 km."""
import datetime as dt
import hashlib
import json
import pathlib
import urllib.request

import numpy as np

import mss

URL = "https://www.ncei.noaa.gov/data/snow-cover-extent/access/nhsce_v01r01_19661004_20261130.nc"
F = mss.ROOT / "data/external/weather/nhsce_v01r01_19661004_20261130.nc"


def main():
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
        day = [t0 + dt.timedelta(days=int(v)) for v in h["time"][:]]
        d = 111.2 * np.hypot(lat - 40.807, (lon - 89.755) * np.cos(np.radians(40.807)))
        cells = np.argsort(np.where(np.isfinite(d), d, 1e9), axis=None)[:4]
        name = next(k for k in h if getattr(h[k], "ndim", 0) == 3)
        k = [i for i, v in enumerate(day) if dt.date(1976, 10, 1) <= v <= dt.date(1977, 4, 30)]
        z = h[name][k[0]:k[-1] + 1]
        # how usual is snow in these weeks of November and December in all years of the record?
        nd = [i for i, v in enumerate(day) if v.month in (11, 12)]
        first = np.unravel_index(cells[0], lat.shape)
        share = float(np.mean([h[name][i][first] == 1 for i in nd]))
    out = dict(source=URL, time_units=units, cells=[], share_of_november_and_december_weeks_with_snow_in_the_nearest_cell_1966_to_2026=share)
    for c in cells:
        i, j = np.unravel_index(c, lat.shape)
        v = z[:, i, j]
        snow = [str(day[k[0] + n]) for n in range(len(v)) if v[n] == 1]
        out["cells"].append(dict(lat=float(lat[i, j]), lon=float(lon[i, j]), km=float(d[i, j]), weeks=len(v), weeks_with_snow=snow, first_with_snow=snow[0] if snow else None))
    weeks = [str(v) for v in day if dt.date(1976, 11, 1) <= v <= dt.date(1976, 12, 27)]
    out["weeks_from_1_november_to_27_december_1976"] = weeks
    out["snow_in_any_of_them_in_the_nearest_cell"] = any(w in out["cells"][0]["weeks_with_snow"] for w in weeks)
    (mss.ROOT / "results/snow_charts.json").write_text(json.dumps(out, indent=1))
    for c in out["cells"]:
        print(f"{c['lat']:.2f} N {c['lon']:.2f} E, {c['km']:.0f} km from C: first week with snow {c['first_with_snow']}, weeks with snow {len(c['weeks_with_snow'])} of {c['weeks']}")
    print("weeks of November and December 1976:", weeks, "snow in the nearest cell:", out["snow_in_any_of_them_in_the_nearest_cell"], "| usual share", round(share, 2), "|", units)


if __name__ == "__main__":
    main()
