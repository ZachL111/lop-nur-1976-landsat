"""Added after Test 4, for the discussion only: how many points of the whole pictures look like snow (reflectance of at least 0.45 in band 5, band 7 at most 0.85 of band 5)?   Writes results/snow_points.json"""
import concurrent.futures as cf
import json

import numpy as np

import mss
import place
import test4_snow


def one(name):
    import rasterio
    k = test4_snow.factors(name)
    raw = {}
    for b in test4_snow.BANDS:
        with rasterio.open(place.path(test4_snow.SC[name], b)) as f:
            raw[b] = f.read(1).astype(np.float32)
    ok = (raw["B4"] > 0) & (raw["B5"] > 0) & (raw["B7"] > 0)
    r5, r7 = raw["B5"] * k["B5"][0] + k["B5"][1], raw["B7"] * k["B7"][0] + k["B7"][1]
    snow = ok & (r5 >= 0.45) & (r7 <= 0.85 * r5)
    return name, int(ok.sum()), int(snow.sum())


def main():
    if not list((mss.EXT / "c2").glob("*_B7.TIF")):
        print("the original pictures are not here; results/snow_points.json is left as it is")
        return
    names = [s["id"] for s in mss.scenes() if place.path(s, "B7").exists() and place.path(s, "B4").exists()]
    out = {}
    with cf.ProcessPoolExecutor(4) as pool:
        for n, a, b in pool.map(one, names):
            out[n] = dict(day=f"{n[17:21]}-{n[21:23]}-{n[23:25]}", points=a, snow_points=b, snow_per_million=round(1e6 * b / a, 1))
    (mss.ROOT / "results/snow_points.json").write_text(json.dumps(out, indent=1))
    for n, x in sorted(out.items(), key=lambda q: q[1]["day"]):
        print(x["day"], n[10:16], x["points"], x["snow_points"], x["snow_per_million"])


if __name__ == "__main__":
    main()
