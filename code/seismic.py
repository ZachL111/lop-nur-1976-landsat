"""How good are the seismic positions of the air bursts at Lop Nur? Compared with the centre of the patch and with the target G0 of the book.   Writes results/seismic.json

Made after the verdict, for information only: the number P in the verdict was fixed with the positions known on 24 December 2026 at 19:29 UTC and stays as it is.
The half-axes are those of Gupta (1995), Table D.1. The areas printed beside them are a quarter smaller than these half-axes give, in every row. With smaller ellipses
every point outside would lie further outside."""
import csv
import json

import numpy as np
from pyproj import Transformer

import mss


def main():
    to = Transformer.from_crs(4326, 32645, always_xy=True)
    pts = {p["label"]: p for p in json.loads((mss.ROOT / "data/manual_points.json").read_text())["points"]}
    g0 = np.array(to.transform(pts["Airburst centre G0"]["lon"], pts["Airburst centre G0"]["lat"]))
    places = dict(patch=np.array(mss.C), G0=g0)
    out = []
    for r in csv.DictReader(open(mss.ROOT / "data/seismic_positions.csv")):
        p = np.array(to.transform(float(r["lon"]), float(r["lat"])))
        row = dict(test=r["test"], source=r["source"], lat=float(r["lat"]), lon=float(r["lon"]))
        for name, q in places.items():
            d = (q - p) / 1000
            row[f"km_from_{name}"] = float(np.hypot(*d))
            row[f"direction_seen_from_{name}_deg"] = float(np.degrees(np.arctan2(-d[0], -d[1])) % 360)
            if r["half_axis_long_km"]:
                a, b, t = float(r["half_axis_long_km"]), float(r["half_axis_short_km"]), np.radians(float(r["long_axis_from_north_deg"]))
                row[f"{name}_in_units_of_the_ellipse"] = float(np.hypot((d[0] * np.sin(t) + d[1] * np.cos(t)) / a, (d[0] * np.cos(t) - d[1] * np.sin(t)) / b))
        out.append(row)
    ours = [r for r in out if r["test"] == "1976-11-17"]
    others = [r for r in out if r["test"] != "1976-11-17"]
    # if the test of 27 June 1973 was at G0 and not at the point that Gupta found in Landsat, all his positions of air bursts move with it
    p73 = np.array(to.transform(pts["Test of 27 June 1973"]["lon"], pts["Test of 27 June 1973"]["lat"]))
    g76 = np.array(to.transform(ours[0]["lon"], ours[0]["lat"]))
    moved = g76 + (g0 - p73)
    res = dict(note="1 is the edge of the ellipse, more than 1 is outside", rows=out, for_1976=dict(nearest_km=min(r["km_from_patch"] for r in ours), farthest_km=max(r["km_from_patch"] for r in ours)),
               other_air_bursts=dict(count=len(others), nearest_to_G0_km=min(r["km_from_G0"] for r in others), farthest_from_G0_km=max(r["km_from_G0"] for r in others), G0_outside_the_ellipse=sum(r["G0_in_units_of_the_ellipse"] > 1 for r in others)),
               km_from_patch_if_the_1973_test_was_at_G0=float(np.hypot(*(moved - np.array(mss.C))) / 1000))
    (mss.ROOT / "results/seismic.json").write_text(json.dumps(res, indent=1))
    for r in out:
        print(f"{r['test']} {r['source']:36s} {r['km_from_patch']:5.1f} km from the patch, {r['km_from_G0']:5.1f} km from G0, in ellipses {r.get('patch_in_units_of_the_ellipse', float('nan')):.2f} {r.get('G0_in_units_of_the_ellipse', float('nan')):.2f}")
    print({k: v for k, v in res.items() if k not in ("rows", "note")})


if __name__ == "__main__":
    main()
