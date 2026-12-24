"""Added after the maps had been seen, not part of any test: does the patch have a tail, and where did the wind blow in the hours after the test?   Writes results/tail.json"""
import json

import numpy as np

import mss
import place

OUT = mss.ROOT / "results/tail.json"


def main():
    use = {x["id"]: x for x in json.loads((mss.ROOT / "results/place.json").read_text())["scenes"]}
    ref = place.load(place.REF)
    r = mss.distance(ref.shape)
    x, y = mss.axes(ref.shape)
    az = np.degrees(np.arctan2(x - mss.C[0], y - mss.C[1])) % 360
    level = float(np.nanmean(ref[r < mss.INNER]))
    names = [n for n, q in use.items() if q["group"] == "control" and q["usable"] and (q["seen"] or 0) > 0.2]
    maps = {n: mss.change(place.load(n), ref, r)[0] for n in names}
    base = np.nanmedian(np.stack(list(maps.values())), axis=0)
    zone = (r >= 14) & (r < 26) & (ref < np.nanpercentile(ref[r < 26], 80))        # the salt crust in the south is left out
    sectors = np.arange(0, 360, 20)

    def profile(d):
        return [float(np.nanmean(d[zone & (az >= a) & (az < a + 20)])) * 100 / level if (zone & (az >= a) & (az < a + 20) & np.isfinite(d)).sum() > 400 else None for a in sectors]

    dec = profile(mss.change(place.load(place.DEC2), ref, r)[0] - base)
    ctrl = [profile(d - base) for d in maps.values()]
    sd = [float(np.std([c[i] for c in ctrl if c[i] is not None], ddof=1)) if sum(c[i] is not None for c in ctrl) > 5 else None for i in range(len(sectors))]
    j = json.loads((mss.ROOT / "data/external/weather/era5_1976.json").read_text())
    t = np.array(j["hourly"]["time"], "datetime64[m]")
    to = (np.array(j["hourly"]["wind_direction_10m"], float) + 180) % 360
    sp = np.array(j["hourly"]["wind_speed_10m"], float)
    k = (t >= np.datetime64("1976-11-17T06:00")) & (t <= np.datetime64("1976-11-17T12:00"))
    rest = (t >= np.datetime64("1976-10-27T04:00")) & (t < np.datetime64("1976-12-02T04:00"))
    best = int(np.nanargmax([v if v is not None else -99 for v in dec]))
    mid = sectors[best] + 10
    near = lambda a, b, w: np.abs((a - b + 180) % 360 - 180) <= w
    res = dict(sector_starts=sectors.tolist(), change_pct=dec, control_sd=sd, highest_sector=[int(sectors[best]), int(sectors[best] + 20)], highest_pct=dec[best],
               wind_towards_deg_6_to_12_utc=[float(v) for v in to[k]], wind_ms_6_to_12_utc=[float(v) for v in sp[k]], share_of_all_hours_with_wind_that_way=float(near(to[rest], mid, 15).mean()), share_of_windy_hours=float(near(to[rest & (sp > 4)], mid, 15).mean()))
    OUT.write_text(json.dumps(res, indent=1))
    for a, v, e in zip(sectors, dec, sd):
        print(f"{a:3d} to {a + 20:3d}: {v if v is None else round(v, 1)} % (controls sd {e if e is None else round(e, 1)})")
    print({k: v for k, v in res.items() if k not in ("sector_starts", "change_pct", "control_sd")})


if __name__ == "__main__":
    main()
