"""Could a thin white veil (haze or cloud) make the patch? And what is the second bright area north of it on 21 December 1976?   Writes results/veil.json

Made after Test 4, when figure 3 was looked at for the paper. It is not part of any rule and does not count in the verdict. The changes in four bands are fitted as in Test 4,
for four areas: the inner circle, its northern and southern half, and the area north of it (6 km west to 8 km east and 11 to 17 km north of C). All are measured on the ground
that the picture of 21 December shows, against the ring of 14 to 22 km. A veil is taken as white, with a reflectance of 0.6 in all bands; only its flat colour matters.

With the original pictures the program also writes data/derived/veil_controls.json with the changes of the control dates. Without them it reads that file."""
import concurrent.futures as cf
import json

import numpy as np

import mss
import place
import test4_snow as t4

OUT, CONTROLS = mss.ROOT / "results/veil.json", mss.KEPT / "veil_controls.json"
WHITE = np.full(4, 0.6)
USE = {x["id"]: x for x in json.loads((mss.ROOT / "results/place.json").read_text())["scenes"]}


def areas(shape):
    x, y = mss.axes(shape)
    x, y, r = (x - mss.C[0]) / 1000, (y - mss.C[1]) / 1000, mss.distance(shape)
    inner, ring = mss.rings(r)
    return r, ring, {"inner circle": inner, "northern half": inner & (y > 0), "southern half": inner & (y <= 0), "north of the circle": (x > -6) & (x < 8) & (y > 11) & (y < 17)}


def changes(name):
    """Change maps in four bands against 27 October 1976."""
    out = []
    for b in t4.BANDS:
        ref = t4.picture(place.REF, b, [0, 0])
        out.append(mss.change(t4.picture(name, b, USE[name]["shift"]), ref, mss.distance(ref.shape))[0])
    return np.stack(out)


def vectors(job):
    """For each area the change against the ring, in reflectance, on the ground 'seen' shows. None if too little of it is there."""
    name, seen, scale = job
    maps = changes(name)
    _, ring, zones = areas(maps[0].shape)
    out = {}
    for z, where in zones.items():
        v = []
        for c, k in zip(maps, scale):
            ok = np.isfinite(c) & seen
            if (ok & where).sum() < 0.5 * (where & seen).sum() or (ok & ring).sum() < 0.4 * (ring & seen).sum():
                v = None
                break
            v.append(float((c[ok & where].mean() - c[ok & ring].mean()) * k))
        out[z] = v
    return out


def main():
    k0 = t4.factors(place.REF)
    scale = [k0[b][0] for b in t4.BANDS]
    ref = [t4.picture(place.REF, b, [0, 0]) for b in t4.BANDS]
    seen = np.isfinite(changes(t4.DATES["1976-12-21"])[1])
    _, _, zones = areas(seen.shape)
    known = json.loads((mss.ROOT / "results/test4_snow.json").read_text())
    silt, snow = np.array(known["silt"]), np.array(known["snow"])

    if all(place.path(t4.SC[place.REF], b).exists() for b in t4.BANDS):
        best = {}
        for n, x in USE.items():
            if x["group"] == "control" and x["usable"] and n != place.REF and t4.SC[n]["level"] == "L1TP" and all(place.path(t4.SC[n], b).exists() for b in t4.BANDS):
                day = x["time"][:10]
                if day not in best or x["seen"] > USE[best[day]]["seen"]:
                    best[day] = n
        with cf.ProcessPoolExecutor(4) as pool:
            got = dict(zip(best, pool.map(vectors, [(n, seen, scale) for n in best.values()])))
        CONTROLS.write_text(json.dumps(got, indent=0))
    controls = json.loads(CONTROLS.read_text())

    res = dict(note="made after Test 4, not part of the rules", areas={})
    now = {day: vectors((name, seen, scale)) for day, name in t4.DATES.items()}
    for z, where in zones.items():
        ground = np.array([np.nanmean(a[where & seen]) * k0[b][0] + k0[b][1] for a, b in zip(ref, t4.BANDS)])
        m = np.array([v[z] for v in controls.values() if v[z] is not None])
        s = np.cov(m.T)
        inv = np.linalg.inv(0.5 * s + 0.5 * np.diag(np.diag(s)))
        row = dict(ground=ground.tolist(), control_dates=len(m), dates={})
        for day in t4.DATES:
            d = np.array(now[day][z])
            fits = {k: t4.fit(d, v - ground, inv) for k, v in (("silt", silt), ("snow", snow), ("veil", WHITE))}
            row["dates"][day] = dict(change=d.tolist(), change_pct=(100 * d / ground).tolist(), red_pct=float(100 * d[1] / ground[1]), **{f"{k}_share": f[0] for k, f in fits.items()}, **{f"{k}_chi2": f[1] for k, f in fits.items()},
                                     veil_minus_silt=fits["veil"][1] - fits["silt"][1], snow_minus_silt=fits["snow"][1] - fits["silt"][1])
        res["areas"][z] = row
    OUT.write_text(json.dumps(res, indent=1))
    for z, row in res["areas"].items():
        for day, x in row["dates"].items():
            print(f"{z:20s} {day}  change {np.round(x['change_pct'], 1)} %   chi-square: silt {x['silt_chi2']:.1f}, veil {x['veil_chi2']:.1f}, snow {x['snow_chi2']:.1f}   ({row['control_dates']} control dates)")


if __name__ == "__main__":
    main()
