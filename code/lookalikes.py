"""Test 5: how often does nature make such a patch?  Pairs of successive pictures in the deserts around, band 5, 240 m.

    python code/lookalikes.py fetch      read every picture, bad points out, averaged to 240 m on one grid per path and row (data/external/wide)
    python code/lookalikes.py run        all trials (results/lookalikes_trials.csv) and the result (results/lookalikes.json)

Details fixed before the run, beyond PREDICTIONS.md: the brightness match of a trial uses every second point in both directions; it needs a quarter of the ground beyond 22 km in the
window; evenness and brightness level are those of the earlier picture; a window counts if it holds at least 10 trial places; errors come from 2,000 draws of whole pairs."""
import concurrent.futures as cf
import csv
import datetime as dt
import hashlib
import json
import sys

import numpy as np

import mss

EXT = mss.ROOT / "data/external/wide"
TRIALS, OUT, MAN = mss.ROOT / "results/lookalikes_trials.csv", mss.ROOT / "results/lookalikes.json", mss.ROOT / "data/manifest/wide_files.tsv"
PX, STEP = 240.0, 10000.0
HIT, LAST = 6.2, 3.1


def when(s):
    return dt.datetime.fromisoformat(s["t"].replace("Z", "+00:00"))


def plan():
    groups = {}
    for s in json.loads((mss.ROOT / "data/manifest/wide.json").read_text()):
        if s["cloud"] is not None and s["cloud"] <= 20:
            groups.setdefault((s["path"], s["row"]), []).append(s)
    pairs = []
    for k, v in sorted(groups.items()):
        v.sort(key=lambda s: s["t"])
        for a, b in zip(v, v[1:]):
            if 9 <= (when(b) - when(a)).total_seconds() / 86400 <= 120 and a["corr"] == b["corr"] == "L1TP":
                pairs.append((k, a, b))
        groups[k] = [s for s in v if s["corr"] == "L1TP"]
    return groups, pairs


def frame(v):
    """One grid for a path and row: UTM zone of its first picture, edges on whole multiples of 240 m that hold all pictures."""
    epsg = v[0]["epsg"]
    boxes = [(s["tr"][2], s["tr"][5] - 60 * s["shape"][0], s["tr"][2] + 60 * s["shape"][1], s["tr"][5]) for s in v if s["epsg"] == epsg]
    w, s, e, n = min(b[0] for b in boxes), min(b[1] for b in boxes), max(b[2] for b in boxes), max(b[3] for b in boxes)
    return epsg, np.floor(w / PX) * PX, np.ceil(n / PX) * PX, int(np.ceil((e - w) / PX)) + 1, int(np.ceil((n - s) / PX)) + 1


def one(job):
    s, (epsg, w, n, cols, rows) = job
    path = EXT / f"{s['id']}.npz"
    if path.exists():
        return None
    import fetch
    import rasterio
    from rasterio.io import MemoryFile
    from rasterio.transform import from_origin
    from rasterio.warp import Resampling, reproject
    raw = fetch.get(s["href"] + "?" + fetch.read_key())
    out = np.zeros((rows * 4, cols * 4), np.uint8)
    with MemoryFile(raw) as m, m.open() as f:
        reproject(f.read(1), out, src_transform=f.transform, src_crs=f.crs, src_nodata=0, dst_transform=from_origin(w, n, 60, 60), dst_crs=f"EPSG:{epsg}", dst_nodata=0, resampling=Resampling.nearest)
    a = out.astype(np.float32)
    a[a == 0] = np.nan
    a = mss.average(mss.clean(a), 4)
    np.savez_compressed(path, dn4=np.where(np.isfinite(a), np.round(a * 4), 0).astype(np.uint16))
    return f"{dt.datetime.now(dt.timezone.utc):%Y-%m-%dT%H:%M:%SZ}\t{s['id']}\t{len(raw)}\t{hashlib.sha256(raw).hexdigest()}\t{s['href']}\n"


def fetch_all():
    EXT.mkdir(parents=True, exist_ok=True)
    groups, pairs = plan()
    need = {s["id"] for p in pairs for s in p[1:]}
    jobs = [(s, frame(v)) for v in groups.values() for s in v if s["id"] in need]
    if not MAN.exists():
        MAN.write_text("fetched_utc\tpicture\tbytes\tsha256\tsource\n")
    print(len(pairs), "pairs,", len(jobs), "pictures", flush=True)
    with cf.ProcessPoolExecutor(10) as pool, open(MAN, "a") as f:
        for k, line in enumerate(pool.map(one, jobs, chunksize=4)):
            if line:
                f.write(line)
            if k % 100 == 99:
                f.flush()
                print(k + 1, dt.datetime.now().strftime("%H:%M:%S"), flush=True)


def load(s):
    a = np.load(EXT / f"{s['id']}.npz")["dn4"].astype(np.float32) / 4
    a[a == 0] = np.nan
    return a


HALF = (int(round(37500 / PX)), int(round(40000 / PX)))
yy, xx = np.mgrid[-HALF[0]:HALF[0] + 1, -HALF[1]:HALF[1] + 1]
RAD = np.hypot(xx, yy) * PX / 1000
INNER, RING = mss.rings(RAD)
FARG = (RAD > mss.FAR) & (yy % 2 == 0) & (xx % 2 == 0)


def trial(a, b, fa, fb, i, j):
    """K and the checks for one place; a earlier, b later picture; fa, fb their fine detail."""
    sl = (slice(i - HALF[0], i + HALF[0] + 1), slice(j - HALF[1], j + HALF[1] + 1))
    p, q = a[sl], b[sl]
    ok = np.isfinite(p) & np.isfinite(q)
    if ok[INNER].mean() < 0.9 or ok[RING].mean() < 0.6 or ok[FARG].mean() < 0.25:
        return None
    level, spread = float(p[ok & INNER].mean()), float(p[ok & INNER].std())
    out = dict(level=level, spread_pct=100 * spread / level)
    if out["spread_pct"] > 16:
        return {**out, "state": "uneven"}
    gain, base, scatter = mss.line(q, p, FARG)
    if not gain > 0 or not np.isfinite(scatter) or 100 * scatter / gain / level > 12:
        return {**out, "state": "no match"}
    d = (q - base) / gain - p
    out["k"] = float(100 * (d[ok & INNER].mean() - d[ok & RING].mean()) / level)
    t = []
    for z in (INNER, FARG):
        x, y = fa[sl][z], fb[sl][z]
        k = np.isfinite(x) & np.isfinite(y)
        x, y = x[k], y[k]
        g = (np.abs(x) < 4 * x.std()) & (np.abs(y) < 4 * y.std())
        t += [np.corrcoef(x[g], y[g])[0, 1], np.polyfit(x[g], y[g], 1)[0]] if g.sum() > 100 else [np.nan, np.nan]
    out.update(texture=float(t[0]), texture_slope=float(t[1] / t[3]))
    out["state"] = "trial" if t[0] >= 0.5 and t[1] / t[3] >= 0.75 else "not clear"
    return out


def pair_run(job):
    """All places of one pair."""
    key, s1, s2, later, fr = job
    epsg, w, n, cols, rows = fr
    a, b = load(s1), load(s2)
    if min(np.isfinite(a).mean(), np.isfinite(b).mean()) < 0.05:
        return key, s1["id"], s2["id"], None, []
    i0, j0, peak = mss.offset(b, a, reach=6)
    if peak < 6:
        return key, s1["id"], s2["id"], peak, []
    b = mss.move(b, i0, j0)
    fa, fb = mss.fine(a, 0.96, PX), mss.fine(b, 0.96, PX)
    from pyproj import Transformer
    tr = Transformer.from_crs(f"EPSG:{epsg}", "EPSG:32645", always_xy=True)
    rowsout, cache = [], {}
    for y in np.arange(np.floor(n / STEP) * STEP, n - rows * PX, -STEP):
        for x in np.arange(np.ceil(w / STEP) * STEP, w + cols * PX, STEP):
            i, j = int((n - y) / PX), int((x - w) / PX)
            if i < HALF[0] or j < HALF[1] or i + HALF[0] >= rows or j + HALF[1] >= cols:
                continue
            t = trial(a, b, fa, fb, i, j)
            if t is None or t["state"] == "uneven":
                continue
            e, m = tr.transform(x, y)
            km = float(np.hypot(e - mss.C[0], m - mss.C[1]) / 1000)
            real = km <= 40 and when(s1).date() < mss.TEST_DAY <= when(s2).date()
            t.update(x=float(x), y=float(y), km_from_patch=km, real=bool(real), window=f"{int((w + cols * PX - x) // 80000)}_{int((n - y) // 75000)}", lasting="")
            if t["state"] == "trial" and t["k"] >= HIT:
                t["lasting"] = "no later picture"
                for s3 in later:
                    if (when(s3) - when(s2)).days > 120:
                        break
                    if s3["id"] not in cache:
                        c = load(s3) if (EXT / f"{s3['id']}.npz").exists() else None
                        if c is not None:
                            ci, cj, cp = mss.offset(c, a, reach=6)
                            c = (mss.move(c, ci, cj), None) if cp >= 6 else None
                            if c is not None:
                                c = (c[0], mss.fine(c[0], 0.96, PX))
                        cache[s3["id"]] = c
                    if cache[s3["id"]] is None:
                        continue
                    u = trial(a, cache[s3["id"]][0], fa, cache[s3["id"]][1], i, j)
                    if u and u["state"] == "trial":
                        t["lasting"], t["k_later"] = ("yes" if u["k"] >= LAST else "no"), u["k"]
                        break
            rowsout.append(t)
    return key, s1["id"], s2["id"], peak, rowsout


FIELDS = ["path", "row", "first", "second", "days", "sun_first", "sun_second", "x", "y", "km_from_patch", "window", "real", "state", "level", "spread_pct", "k", "texture", "texture_slope", "lasting", "k_later"]


def run():
    groups, pairs = plan()
    frames = {k: frame(v) for k, v in groups.items() if v}
    jobs = [(k, a, b, [s for s in groups[k] if s["t"] > b["t"]], frames[k]) for k, a, b in pairs]
    info = {(a["id"], b["id"]): (k, (when(b) - when(a)).days, a["sun"], b["sun"]) for k, a, b in pairs}
    n = 0
    with cf.ProcessPoolExecutor(10) as pool, open(TRIALS, "w", newline="") as f:
        w = csv.DictWriter(f, FIELDS, restval="", extrasaction="ignore")
        w.writeheader()
        for key, s1, s2, peak, rows in pool.map(pair_run, jobs, chunksize=2):
            k, days, u1, u2 = info[(s1, s2)]
            for t in rows:
                w.writerow({**{q: (f"{v:.4g}" if isinstance(v, float) and q not in ("x", "y") else v) for q, v in t.items()}, "path": k[0], "row": k[1], "first": s1, "second": s2, "days": days, "sun_first": round(u1, 1), "sun_second": round(u2, 1)})
            n += 1
            if n % 50 == 0:
                print(n, "of", len(jobs), dt.datetime.now().strftime("%H:%M:%S"), flush=True)
    result()


def result():
    rows = list(csv.DictReader(open(TRIALS)))
    t = [r for r in rows if r["state"] == "trial" and r["real"] == "False"]
    rng = np.random.default_rng(1976)
    res = dict(pairs_planned=len(plan()[1]), pairs_with_trials=len({(r["first"], r["second"]) for r in t}), hit_pct=HIT, lasting_pct=LAST, groups={})
    for name, keep in (("low sun", lambda r: float(r["sun_second"]) < 30), ("all", lambda r: True)):
        g = [r for r in t if keep(r)]
        by, win = {}, {}
        for r in g:
            p = (r["first"], r["second"])
            hit, last = float(r["k"]) >= HIT, r["lasting"] == "yes"
            c = by.setdefault(p, [0, 0, 0])
            c[0] += 1; c[1] += hit; c[2] += last
            v = win.setdefault(p, {}).setdefault(r["window"], [0, 0, 0])
            v[0] += 1; v[1] += hit; v[2] += last
        pl = np.array(list(by.values()))
        wi = [np.array([[1, v[1] > 0, v[2] > 0] for v in win[p].values() if v[0] >= 10]).reshape(-1, 3).sum(0) for p in by]
        wi = np.array(wi)
        draw = rng.integers(0, len(pl), (2000, len(pl)))
        rate = pl[draw].sum(1)
        wrate = wi[draw].sum(1)
        hits = [r for r in g if float(r["k"]) >= HIT]
        res["groups"][name] = dict(pairs=len(pl), trials=int(pl[:, 0].sum()), hits=int(pl[:, 1].sum()), lasting=int(pl[:, 2].sum()), pairs_with_hits=int((pl[:, 1] > 0).sum()), hits_without_later_picture=sum(r["lasting"] == "no later picture" for r in hits),
                                   rate=float(pl[:, 1].sum() / pl[:, 0].sum()), rate_upper95=float(np.percentile(rate[:, 1] / rate[:, 0], 95)),
                                   windows=int(wi[:, 0].sum()), windows_with_hit=int(wi[:, 1].sum()), windows_with_lasting_hit=int(wi[:, 2].sum()), window_rate=float(wi[:, 1].sum() / wi[:, 0].sum()),
                                   window_rate_upper95=float(np.percentile(wrate[:, 1] / np.maximum(wrate[:, 0], 1), 95)), window_lasting_rate=float((wi[:, 2].sum() + 0.5) / (wi[:, 0].sum() + 1)),
                                   darker_hits=sum(float(r["k"]) <= -HIT for r in g), highest=sorted((float(r["k"]) for r in g), reverse=True)[:10])
    worst = max(res["groups"].values(), key=lambda x: x["rate"])
    res["result"] = "PASS" if worst["rate_upper95"] <= 0.025 else ("FAIL" if worst["rate"] >= 0.05 else "UNCLEAR")
    real = [r for r in rows if r["real"] == "True" and r["state"] == "trial"]
    res["real_case"] = sorted(({k: r[k] for k in ("first", "second", "k", "km_from_patch", "lasting", "k_later")} for r in real if float(r["k"]) >= HIT), key=lambda r: -float(r["k"]))[:12]
    OUT.write_text(json.dumps(res, indent=1))
    for k, v in res["groups"].items():
        print(k, v)
    print("real case:", res["real_case"][:5])
    print("Test 5:", res["result"])


if __name__ == "__main__":
    {"fetch": fetch_all, "run": run, "result": result}[sys.argv[1]]()
