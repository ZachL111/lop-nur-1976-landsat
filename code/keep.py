"""The small parts of the originals that the repository keeps, so that the results can be worked out again without the 2.7 GB of data/external.

    python code/keep.py        needs the originals; writes data/derived/window, data/derived/weather and data/derived/target.npz
    python code/keep.py gauges      only the two rain gauges

window     the 80 by 75 km window of Tests 1 and 4 at 60 m, exactly the points that the tests read: 27 October and 2 December 1976 in both processings, 21 December 1976 in the
           present one, bands 4 to 7; and the description files of the three pictures
weather    ERA5 at the patch, hour by hour (Open-Meteo), the columns of the station reports that code/weather.py uses, October 1976 to May 1977, and rain and snow at the
           two nearest gauges, 15 October 1976 to 15 January 1977
target     10 by 10 km of film around the range's target circle on three dates, 16 m, for figure 7
The other derived files are written by the programs of their tests."""
import csv
import json
import shutil
import sys

import numpy as np
from PIL import Image

import kh9_marks
import mss
import place
import test4_snow

WINDOW, WEATHER = mss.KEPT / "window", mss.KEPT / "weather"
OLD = [f"LM02_L1TP_151032_{d}_01_T2" for d in ("19761027_20180424", "19761202_20180425")]
COLUMNS = ["STATION", "DATE", "LATITUDE", "LONGITUDE", "NAME", "TEMP", "MXSPD", "PRCP", "SNDP", "FRSHTT"]
TARGET = {"11 September 1976": "300532", "24 July 1977": "100148", "16 September 1977": "300528"}


def gauges():
    """Tikanlik and Ruoqiang, from the files of GHCN-Daily. The file has rain and melted snow in tenths of a millimetre, padded with blanks."""
    with open(WEATHER / "rain_gauges.csv", "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["STATION", "NAME", "LATITUDE", "LONGITUDE", "DATE", "PRCP_tenths_mm", "PRCP_ATTRIBUTES", "SNWD_mm"])
        for s in ("CHM00051765", "CHM00051777"):
            for r in csv.DictReader(open(mss.EXT / "ghcn" / f"{s}.csv")):
                if "1976-10-15" <= r["DATE"] <= "1977-01-15":
                    w.writerow([r["STATION"], r["NAME"], r["LATITUDE"], r["LONGITUDE"], r["DATE"], r["PRCP"].strip(), r["PRCP_ATTRIBUTES"], r["SNWD"].strip()])


def main():
    WINDOW.mkdir(parents=True, exist_ok=True)
    WEATHER.mkdir(exist_ok=True)
    new = [test4_snow.SC[n] for n in (place.REF, *test4_snow.DATES.values())]
    files = [place.path(s, b) for s in new for b in test4_snow.BANDS] + [mss.EXT / "c1" / f"{n}_{b}.TIF" for n in OLD for b in test4_snow.BANDS]
    for f in files:
        a = np.nan_to_num(mss.read(f)).astype(np.uint8)
        Image.fromarray(a).save(WINDOW / f"{f.stem}.png", optimize=True)
        assert (np.array(Image.open(WINDOW / f"{f.stem}.png")) == a).all()
    for s in new:
        shutil.copy(place.path(s, "MTL"), WINDOW)
    shutil.copy(mss.EXT / "weather/era5_1976.json", WEATHER)
    with open(WEATHER / "stations.csv", "w", newline="") as f:
        w = csv.DictWriter(f, COLUMNS, extrasaction="ignore", lineterminator="\n")
        w.writeheader()
        for p in sorted((mss.EXT / "weather").glob("gsod_1976_*.csv")):
            for y in ("1976", "1977"):
                w.writerows({**r, "STATION": p.stem[-5:]} for r in csv.DictReader(open(p.parent / p.name.replace("1976", y))) if "1976-10-01" <= r["DATE"] < "1977-06-01")
    gauges()
    spot = next(m for m in json.loads((mss.ROOT / "results/kh9_blind.json").read_text())["marks"] if m["counts"])
    out = {}
    for day, operation in TARGET.items():
        z, _ = kh9_marks.square(operation, spot["east"], spot["north"])
        n, h = z.shape[0] // 2, int(5000 / kh9_marks.STEP)
        z = z[n - h:n + h, n - h:n + h]
        lo, hi = np.nanpercentile(z, [0.2, 99.95])
        out[day] = np.where(np.isfinite(z), np.clip(np.round((z - lo) / (hi - lo) * 254 + 1), 1, 255), 0).astype(np.uint8)
    np.savez_compressed(mss.KEPT / "target.npz", centre=np.array([spot["east"], spot["north"]]), step=kh9_marks.STEP, **out)
    print(len(files), "windows,", {k: v.shape for k, v in out.items()})


if __name__ == "__main__":
    gauges() if "gauges" in sys.argv[1:] else main()
