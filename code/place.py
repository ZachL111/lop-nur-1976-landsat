"""Tests 2 and 3: the same place in every picture that touches the patch, band 5.

    python code/place.py grids      cut every picture to the window at 120 m, bad points out, lined up with 27 October 1976 (data/derived/place)
    python code/place.py measure    all numbers and the results of Tests 2 and 3 (results/place.json)"""
import concurrent.futures as cf
import datetime as dt
import json
import sys

import numpy as np
from scipy import ndimage as ndi

import mss

GRID = mss.ROOT / "data/derived/place"
OUT = mss.ROOT / "results/place.json"
REF, DEC2 = "LM02_L1TP_151032_19761027_02_T2", "LM02_L1TP_151032_19761202_02_T2"
PX, BLOCK = 120.0, 25                       # 120 m points, blocks of 25 points (3 km) for the search for clear ground
MARGIN = 36000.0                            # pictures without ground control can be tens of kilometres off


def path(s, band="B5"):
    return mss.ROOT / "data/external/c2" / s["href"][band].rsplit("/", 1)[1]


def cut(s):
    """One picture on the grid of the window, lined up with the reference."""
    ref = mss.average(mss.clean(mss.read(path(next(x for x in mss.scenes() if x["id"] == REF)))), 2)
    a = mss.average(mss.clean(mss.read(path(s))), 2)
    if np.isfinite(a).mean() < 0.02 and s["level"] == "L1TP":
        return s["id"], None, 0, 0, 0.0
    if s["level"] == "L1TP":
        i, j, peak = mss.offset(a, ref) if s["id"] != REF else (0, 0, 99.0)
        return s["id"], mss.move(a, i, j), i, j, peak
    w, so, e, n = mss.WINDOW
    big = mss.average(mss.clean(mss.read(path(s), (w - MARGIN, so - MARGIN, e + MARGIN, n + MARGIN))), 2)
    k = int(MARGIN / PX)
    full = np.full_like(big, np.nan)
    full[k:k + ref.shape[0], k:k + ref.shape[1]] = ref
    i, j, peak = mss.offset(big, full, reach=k - 1)
    peak = peak if peak >= 8 else 0.0       # so many places are tried here that a peak of 6 can be chance
    return s["id"], mss.move(big, i, j)[k:k + ref.shape[0], k:k + ref.shape[1]], i, j, peak


def grids():
    GRID.mkdir(parents=True, exist_ok=True)
    out = {}
    with cf.ProcessPoolExecutor(8) as pool:
        for name, a, i, j, peak in pool.map(cut, mss.scenes()):
            out[name] = dict(shift=[i, j], peak=peak)
            if a is not None:
                np.savez_compressed(GRID / f"{name}.npz", dn4=np.where(np.isfinite(a), np.round(a * 4), 0).astype(np.uint16))
    (GRID / "shifts.json").write_text(json.dumps(out, indent=0))
    print(len(out), "pictures cut")


def load(name):
    p = GRID / f"{name}.npz"
    if not p.exists():
        return None
    a = np.load(p)["dn4"].astype(np.float32) / 4
    a[a == 0] = np.nan
    return a


def blocks(a, b):
    """Clear ground, block by block: correlation of the fine detail with the reference at least 0.5 and slope at least 0.75 of the usual slope outside the patch."""
    r = mss.distance(b.shape)
    x, y = mss.fine(b, 0.96, PX), mss.fine(a, 0.96, PX)
    h, w = b.shape[0] // BLOCK, b.shape[1] // BLOCK
    cor, slo = np.full((h, w), np.nan), np.full((h, w), np.nan)
    for i in range(h):
        for j in range(w):
            p, q = (z[i * BLOCK:(i + 1) * BLOCK, j * BLOCK:(j + 1) * BLOCK].ravel() for z in (x, y))
            k = np.isfinite(p) & np.isfinite(q)
            if k.sum() >= BLOCK * BLOCK / 2:
                p, q = p[k], q[k]
                g = (np.abs(p) < 4 * p.std()) & (np.abs(q) < 4 * q.std())
                if g.sum() < 100:           # a block without any detail
                    continue
                cor[i, j], slo[i, j] = np.corrcoef(p[g], q[g])[0, 1], np.polyfit(p[g], q[g], 1)[0]
    far = r[BLOCK // 2::BLOCK, BLOCK // 2::BLOCK][:h, :w] > mss.FAR
    good = far & (cor >= 0.5)
    usual = np.median(slo[good]) if good.sum() >= 10 else np.nan
    clear = (cor >= 0.5) & (slo >= 0.75 * usual)
    big = np.zeros(b.shape, bool)
    big[:h * BLOCK, :w * BLOCK] = np.kron(clear, np.ones((BLOCK, BLOCK), bool))
    return big, float(usual), int(good.sum())


def smooth(d):
    ok = np.isfinite(d)
    n = ndi.uniform_filter(ok.astype(np.float32), 9)
    return np.where(ok & (n > 0.3), ndi.uniform_filter(np.where(ok, d, 0), 9) / np.maximum(n, 1e-3), np.nan)


def strength(d, pattern, where):
    """Slope of a change map on the pattern of 2 December, with a free constant."""
    k = where & np.isfinite(d) & np.isfinite(pattern)
    if k.sum() < 200:
        return float("nan")
    return float(np.polyfit(pattern[k], d[k], 1)[0])


def measure():
    sc = {s["id"]: s for s in mss.scenes()}
    shifts = json.loads((GRID / "shifts.json").read_text())
    ref = load(REF)
    r = mss.distance(ref.shape)
    inner, near, zone = r < mss.INNER, r < 12, r < 22
    level = float(np.nanmean(ref[inner]))
    rows, maps, clear = [], {}, {}
    for name, s in sc.items():
        a = load(name)
        day = dt.date.fromisoformat(s["time"][:10])
        row = dict(id=name, time=s["time"], sun=s["sun_elevation"], cloud=s["cloud"], days_after=(day - mss.TEST_DAY).days, shift=shifts[name]["shift"], peak=shifts[name]["peak"], group="control" if day < mss.TEST_DAY or (day - mss.TEST_DAY).days > 182 else "after")
        rows.append(row)
        if a is None or np.isfinite(a[r > mss.FAR]).sum() < 5000:
            row.update(usable=False, why="too little of the window")
            continue
        d, gain, base, scatter = mss.change(a, ref, r)
        k, seen = mss.contrast(d, ref, r)
        c1, s1 = mss.texture(a, ref, inner, PX)
        c2, s2 = mss.texture(a, ref, r > mss.FAR, PX)
        big, usual, nfar = blocks(a, ref)
        row.update(contrast_pct=k if seen >= 0.2 else None, seen=seen, scatter_pct=100 * scatter / level, texture=c1, texture_slope=s1 / s2 if s2 else None, texture_outside=c2,
                   clear_blocks_outside=nfar, clear_within_12km=float((big & near & np.isfinite(a)).sum() / near.sum()))
        row["usable"] = bool(100 * scatter / level <= 12 and gain > 0 and row["peak"] >= 6)
        if not row["usable"]:
            row["why"] = "match" if row["peak"] >= 6 else "shift not found"
        row["clear"] = bool(c1 >= 0.5 and s1 / s2 >= 0.75) if np.isfinite(c1) else None
        # for the pattern strength the match uses clear ground only
        where = (r > mss.FAR) & big
        if (where & np.isfinite(a)).sum() >= 3000 and row["peak"] >= 6:
            g, b0, sca = mss.line(a, ref, where)
            if g > 0:
                maps[name], clear[name] = (a - b0) / g, big
    use = {x["id"]: x for x in rows}
    controls = [n for n, x in use.items() if x["group"] == "control" and x["usable"] and n in maps]

    def composite(leave_out):
        return np.nanmedian(np.stack([np.where(clear[n], maps[n], np.nan) for n in controls if use[n]["time"][:10] not in leave_out]), axis=0)

    import warnings
    warnings.simplefilter("ignore", RuntimeWarning)
    whole = composite(set())
    for n in maps:
        day = use[n]["time"][:10]
        base = composite({day}) if n in controls else whole
        pattern = smooth(maps[DEC2] - base)
        here = zone & clear[n]
        use[n]["strength"] = strength(smooth(maps[n] - base), pattern, here) if (here & near).sum() > 0 else float("nan")
        # error: the same measure for all control dates on the same ground
        other = []
        for m in controls:
            if use[m]["time"][:10] != day:
                bm = composite({use[m]["time"][:10], day})
                v = strength(smooth(maps[m] - bm), smooth(maps[DEC2] - bm), here & clear[m])
                if np.isfinite(v) and (here & clear[m] & near & np.isfinite(maps[m])).sum() >= 0.5 * (here & near).sum():
                    other.append(v)
        use[n]["strength_error"] = float(np.std(other, ddof=1)) if len(other) > 3 else None
        use[n]["strength_controls"] = [float(np.mean(other)), len(other)] if other else None
    res = dict(level=level, scenes=rows)

    # Test 2
    best = {}
    for x in rows:
        if x["group"] != "control" or not x["usable"]:
            continue
        day = x["time"][:10]
        if day not in best or x["seen"] > best[day]["seen"]:
            best[day] = x
    k = {d: x["contrast_pct"] for d, x in best.items() if x["contrast_pct"] is not None and x["id"] != REF}
    s = {d: x.get("strength") for d, x in best.items() if x["contrast_pct"] is None and np.isfinite(x.get("strength", np.nan))}
    hits = [d for d, v in k.items() if v >= 6.2] + [d for d, v in s.items() if v >= 0.67]
    v = np.array(list(k.values()))
    res["test2"] = dict(limit_pct=6.2, dates_by_contrast=k, dates_by_strength=s, n=len(k), mean=float(v.mean()), sd=float(v.std(ddof=1)), lowest=float(v.min()), highest=float(v.max()), hits=hits,
                        clear_only={d: x for d, x in k.items() if best[d]["clear"]}, result="PASS" if not hits else ("UNCLEAR" if len(hits) == 1 else "FAIL"))

    # Test 3a
    before = [x for x in rows if x["time"][:10] == "1976-11-14"]
    res["test3a"] = [dict(id=x["id"], clear_within_12km=x.get("clear_within_12km"), strength=x.get("strength"), error=x.get("strength_error"), usable=x["usable"], why=x.get("why")) for x in before]
    good = [x for x in before if (x.get("clear_within_12km") or 0) >= 0.15 and np.isfinite(x.get("strength", np.nan))]
    if not good:
        a_ = "NO DATA"
    else:
        x = max(good, key=lambda x: x["clear_within_12km"])
        a_ = "FAIL" if x["strength"] > 0.67 else ("PASS" if x["strength"] < 0.33 and x["strength_error"] is not None and x["strength"] + 2 * x["strength_error"] < 0.5 else "UNCLEAR")
    # Test 3b
    pick = lambda days: [n for n in maps if use[n]["time"][:10] in days and use[n]["usable"]]
    mean = lambda names: np.nanmean(np.stack([np.where(clear[n], maps[n], np.nan) for n in names]), axis=0)
    octo, march = {"1976-10-27", "1976-10-28"}, {"1977-03-02", "1977-03-03"}
    pat = smooth(maps[DEC2] - composite(octo))
    s3b = strength(smooth(mean(pick(march)) - mean(pick(octo))), pat, zone)
    pairs, days = [], sorted({use[n]["time"][:10] for n in controls})
    sun = {d: float(np.mean([use[n]["sun"] for n in controls if use[n]["time"][:10] == d])) for d in days}
    full = {d: [n for n in controls if use[n]["time"][:10] == d] for d in days}
    for i, d1 in enumerate(days):
        for d2 in days[i + 1:]:
            if abs(sun[d1] - sun[d2]) <= 5 and (dt.date.fromisoformat(d2) - dt.date.fromisoformat(d1)).days > 1:
                p1, p2 = mean(full[d1]), mean(full[d2])
                both = np.isfinite(p1) & np.isfinite(p2)
                if (both & near).sum() >= 0.4 * near.sum():
                    pairs.append((d1, d2, strength(smooth(p2 - p1), smooth(maps[DEC2] - composite({d1, d2})), zone)))
    err = float(np.sqrt(np.mean([p[2] ** 2 for p in pairs]))) if pairs else float("nan")
    b_ = "PASS" if s3b >= 0.15 and s3b >= 2 * err else "UNCLEAR"
    res["test3b"] = dict(october=pick(octo), march=pick(march), strength=s3b, error=err, pairs=pairs, result=b_)
    # Test 3c
    late = [x for x in rows if x["time"] >= "1978-11" and np.isfinite(x.get("strength", np.nan))]
    res["test3c"] = [dict(id=x["id"], sun=x["sun"], clear_within_12km=x["clear_within_12km"], strength=x["strength"], error=x["strength_error"], usable=x["usable"]) for x in late]
    res["test3a_result"], res["test3_result"] = a_, "FAIL" if a_ == "FAIL" else ("PASS" if "PASS" in (a_, b_) else ("NO DATA" if a_ == "NO DATA" and not np.isfinite(s3b) else "UNCLEAR"))
    OUT.write_text(json.dumps(res, indent=1, allow_nan=True))
    fmt = lambda v, f: "   -  " if v is None or not np.isfinite(v) else format(v, f)
    for x in rows:
        if "seen" in x:
            print(x["time"][:10], x["id"][5:16], f"sun {x['sun']:4.1f} seen {x['seen']:.2f} scatter {x['scatter_pct']:5.1f} peak {x['peak']:5.1f} shift {x['shift']} K {fmt(x['contrast_pct'], '+6.1f')} clear12 {x['clear_within_12km']:.2f} tex {fmt(x['texture'], '.2f')} s {fmt(x.get('strength'), '+.2f')} +- {fmt(x.get('strength_error'), '.2f')}", "usable" if x["usable"] else x["why"], x["group"])
        else:
            print(x["time"][:10], x["id"][5:16], x["why"])
    t = res["test2"]
    print(f"Test 2: {t['result']}  {t['n']} control dates, mean {t['mean']:+.2f}, sd {t['sd']:.2f}, {t['lowest']:+.1f} to {t['highest']:+.1f} %; by strength {t['dates_by_strength']}; hits {t['hits']}")
    print("Test 3a:", a_, res["test3a"]); print(f"Test 3b: {b_}  s = {s3b:+.2f}, error {err:.2f} from {len(pairs)} pairs"); print("Test 3c:", res["test3c"]); print("Test 3:", res["test3_result"])


if __name__ == "__main__":
    {"grids": grids, "measure": measure}[sys.argv[1]]()
