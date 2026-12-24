"""Test 4: snow or frost?   Writes results/test4_snow.json

The change of the patch in bands 4 to 7 (reflectance, scale of 27 October 1976) is fitted with "snow minus ground" and with "silt minus ground", one free strength each.
Fixed before the run: the snow points are those of the picture of 2 December 1976 with a reflectance of at least 0.45 in band 5, band 7 at most 0.85 of band 5 and no value at the
top of the scale, if there are at least 500 of them; the silt points are those within 25 km of C above the 90th percentile of band 5 in the window on 27 October 1976. The change is
taken as it is; the same with the mean of the control dates taken off is given beside it.

With the original pictures the program also writes data/derived/test4_controls.json: the changes of the control dates and the number of snow points in
the whole picture. Without them it reads these two from there; the three pictures of 1976 themselves are then read from the windows kept in the repository."""
import json

import numpy as np

import mss
import place

OUT, CONTROLS = mss.ROOT / "results/test4_snow.json", mss.KEPT / "test4_controls.json"
BANDS = ("B4", "B5", "B6", "B7")
SC = {s["id"]: s for s in mss.scenes()}
DATES = {"1976-12-02": "LM02_L1TP_151032_19761202_02_T2", "1976-12-21": "LM02_L1TP_152032_19761221_02_T2"}


def factors(name):
    p = place.path(SC[name], "MTL")
    m = json.loads((p if p.exists() else mss.KEPT / "window" / p.name).read_text())["LANDSAT_METADATA_FILE"]
    sun = np.sin(np.radians(float(m["IMAGE_ATTRIBUTES"]["SUN_ELEVATION"])))
    r = m["LEVEL1_RADIOMETRIC_RESCALING"]
    return {b: (float(r[f"REFLECTANCE_MULT_BAND_{b[1]}"]) / sun, float(r[f"REFLECTANCE_ADD_BAND_{b[1]}"]) / sun) for b in BANDS}


def picture(name, band, shift):
    s = SC[name]
    if s["level"] != "L1TP":
        return None
    return mss.move(mss.average(mss.clean(mss.read(place.path(s, band))), 2), *shift)


def fit(d, v, inv):
    a = max(0.0, float(v @ inv @ d / (v @ inv @ v)))
    e = d - a * v
    return a, float(e @ inv @ e)


def main():
    use = {x["id"]: x for x in json.loads((mss.ROOT / "results/place.json").read_text())["scenes"]}
    ref = {b: picture(place.REF, b, [0, 0]) for b in BANDS}
    k0 = factors(place.REF)
    r = mss.distance(ref["B5"].shape)
    inner, ring = mss.rings(r)
    ground = np.array([np.nanmean(ref[b][inner]) * k0[b][0] + k0[b][1] for b in BANDS])
    bright = (r < 25) & (ref["B5"] > np.nanpercentile(ref["B5"], 90))
    silt = np.array([np.nanmean(ref[b][bright]) * k0[b][0] + k0[b][1] for b in BANDS])

    # snow in the whole picture of 2 December
    originals = all(place.path(SC[DATES["1976-12-02"]], b).exists() for b in BANDS)
    if originals:
        import rasterio
        kd = factors(DATES["1976-12-02"])
        raw = {}
        for b in BANDS:
            with rasterio.open(place.path(SC[DATES["1976-12-02"]], b)) as f:
                raw[b] = f.read(1).astype(float)
        top = np.max([raw[b] for b in BANDS], axis=0) >= 250
        refl = {b: raw[b] * kd[b][0] + kd[b][1] for b in BANDS}
        is_snow = (refl["B5"] >= 0.45) & (refl["B7"] <= 0.85 * refl["B5"]) & ~top & (raw["B4"] > 0) & (raw["B7"] > 0)
        kept = dict(snow_points=int(is_snow.sum()), controls={})
    else:
        kept = json.loads(CONTROLS.read_text())
    n_snow = kept["snow_points"]
    assert originals or n_snow < 500, "the snow colours need the original picture"
    snow = np.array([np.median(refl[b][is_snow]) for b in BANDS]) if n_snow >= 500 else np.array([0.80, 0.78, 0.74, 0.62])

    maps = {}

    def changes(name):
        if name not in maps:
            maps[name] = {}
            for b in BANDS:
                a = picture(name, b, use[name]["shift"])
                maps[name][b] = mss.change(a, ref[b], r)[0]
        return maps[name]

    def vector(name, inside, around):
        out = []
        for b in BANDS:
            d = changes(name)[b]
            ok = np.isfinite(d)
            out.append((d[ok & inside].mean() - d[ok & around].mean()) * k0[b][0])
        return np.array(out)

    best = {}
    for n, x in use.items():
        if x["group"] == "control" and x["usable"] and n != place.REF and SC[n]["level"] == "L1TP" and (x["seen"] or 0) >= 0.45:
            day = x["time"][:10]
            if day not in best or x["seen"] > use[best[day]]["seen"]:
                best[day] = n
    res = dict(ground=ground.tolist(), silt=silt.tolist(), snow=snow.tolist(), snow_points=n_snow, dates={})
    verdicts = {}
    for day, name in DATES.items():
        seen = np.isfinite(changes(name)["B5"])
        inside, around = inner & seen, ring & seen
        d = vector(name, inside, around)
        if originals:
            cv = {}
            for c, n in best.items():
                ok = np.isfinite(changes(n)["B5"])
                if (ok & inside).sum() >= 0.9 * inside.sum() and (ok & around).sum() >= 0.6 * around.sum():
                    cv[c] = vector(n, inside, around)
            kept["controls"][day] = {c: v.tolist() for c, v in cv.items()}
        else:
            cv = {c: np.array(v) for c, v in kept["controls"][day].items()}
        m = np.array(list(cv.values()))
        s = np.cov(m.T)
        inv = np.linalg.inv(0.5 * s + 0.5 * np.diag(np.diag(s)))
        out = dict(change=d.tolist(), change_pct=(100 * d / ground).tolist(), control_dates=sorted(cv), control_mean=m.mean(0).tolist(), control_sd=m.std(0, ddof=1).tolist())
        for key, dd in (("as_it_is", d), ("control_mean_off", d - m.mean(0))):
            fs, fg = fit(dd, snow - ground, inv), fit(dd, silt - ground, inv)
            out[key] = dict(snow_share=fs[0], snow_chi2=fs[1], silt_share=fg[0], silt_chi2=fg[1], snow_minus_silt=fs[1] - fg[1])
        res["dates"][day] = out
        x = out["as_it_is"]
        verdicts[day] = "bad fits" if min(x["snow_chi2"], x["silt_chi2"]) > 20 else ("silt" if x["snow_minus_silt"] >= 6 else ("snow" if x["snow_minus_silt"] <= -6 else "open"))
    a, b = verdicts["1976-12-02"], verdicts["1976-12-21"]
    better = res["dates"]["1976-12-02"]["as_it_is"]["snow_minus_silt"] >= 0
    res["verdicts"] = verdicts
    res["result"] = "FAIL" if "snow" in (a, b) else ("PASS" if b == "silt" and better and a != "bad fits" else "UNCLEAR")
    OUT.write_text(json.dumps(res, indent=1))
    if originals:
        CONTROLS.write_text(json.dumps(kept, indent=1))
    np.set_printoptions(precision=4, suppress=True)
    print("ground", ground, "silt", silt, "snow", snow, "from", n_snow, "points")
    for day, x in res["dates"].items():
        print(day, "change in reflectance", np.array(x["change"]), "=", np.round(x["change_pct"], 1), "%  control sd", np.array(x["control_sd"]), len(x["control_dates"]), "dates")
        for k in ("as_it_is", "control_mean_off"):
            print("   ", k, {a: round(b, 3) for a, b in x[k].items()})
    print("Test 4:", res["result"], verdicts)


if __name__ == "__main__":
    main()
