"""How often does nature put such a patch near a given point? One measured number in the place of w, P and Test 7.

    python code/targets.py run        needs the pictures of Test 5 (data/external/wide); writes data/derived/targets.npz and data/derived/round.csv
    python code/targets.py result     works out results/targets.json from these two files

Made after the verdict, for a point of the hostile review. It is not part of any rule and does not count in the verdict. Test 5 lays its circles on a net of 10 km, but the centre
of the patch was chosen after the change had been seen. Here nature gets the same freedom: the same trial, with the same checks, on a net of 2 km, for the pairs of Test 5 whose
later picture has the sun below 30 degrees.
  1  The windows of Test 5 again: how many hold a rise of 6.2 % or more on any place of the fine net?
  2  Pretended targets: every place of the 10 km net that counts as a trial is taken as a target in the middle of its own window of 80 by 75 km, as G0 lies near the middle of ours.
     In how many windows is there a rise of 6.2 % or more within 8 km of the target, if nothing rises as much more than 20 km from it? That is what was seen here.
     Ground that cannot carry a patch by the rules of Test 5 (uneven, clouded, not matched) makes such a case rarer, so this is given by the share of the window that can.
  3  How round are the natural patches? A flat disc with free centre and radius is fitted to the change map around the best place of each window, and to the real patch."""
import concurrent.futures as cf
import csv
import datetime as dt
import json
import os
import sys

import numpy as np

import lookalikes as la
import mss

FINE = 2000.0
KEPT, ROUND, OUT = mss.KEPT / "targets.npz", mss.KEPT / "round.csv", mss.ROOT / "results/targets.json"
G0 = (40.786675, 89.726231)
NONE = -32768                                               # this place does not count as a trial


def disc(d):
    """The flat disc that explains most of a change map (nan where nothing is seen; 240 m; its middle is the best place): share of the variance inside two radii, radius, shift of the middle, height."""
    d = mss.average(d, 3)
    h, s = d.shape[0] // 2, 3 * la.PX / 1000
    y, x = np.mgrid[-h:h + 1, -h:h + 1] * s
    best = (-1.0,)
    for radius in np.arange(6, 18.1, 1.5):
        for east in np.arange(-5, 5.1, 1.25):
            for north in np.arange(-5, 5.1, 1.25):
                r = np.hypot(x - east, -y - north)
                k = (r < 2 * radius) & np.isfinite(d)
                if k.sum() < 200:
                    continue
                m, v = np.clip((radius + 0.5 - r[k]), 0, 1), d[k]
                m, v = m - m.mean(), v - v.mean()
                c = (m @ v) / (m @ m)
                share = c * c * (m @ m) / (v @ v) if c > 0 else 0.0
                if share > best[0]:
                    best = (float(share), float(radius), float(east), float(north), float(c))
    return best


def around(a, b, i, j, half=139):
    """Change map in percent around a place, matched as in the trial; 279 points = 93 blocks of 0.72 km."""
    sl = (slice(i - la.HALF[0], i + la.HALF[0] + 1), slice(j - la.HALF[1], j + la.HALF[1] + 1))
    p, q = a[sl], b[sl]
    gain, base, _ = mss.line(q, p, la.FARG)
    level = np.nanmean(p[la.INNER & np.isfinite(q)])
    d = 100 * ((q - base) / gain - p) / level
    ci, cj = la.HALF
    return d[ci - half:ci + half + 1, cj - half:cj + half + 1]


def one(job):
    key, s1, s2, later, (epsg, w, n, cols, rows) = job
    a, b = la.load(s1), la.load(s2)
    if min(np.isfinite(a).mean(), np.isfinite(b).mean()) < 0.05:
        return None
    i0, j0, peak = mss.offset(b, a, reach=6)
    if peak < 6:
        return None
    b = mss.move(b, i0, j0)
    fa, fb = mss.fine(a, 0.96, la.PX), mss.fine(b, 0.96, la.PX)
    ys = np.arange(np.floor(n / FINE) * FINE, n - rows * la.PX, -FINE)
    xs = np.arange(np.ceil(w / FINE) * FINE, w + cols * la.PX, FINE)
    out = np.full((len(ys), len(xs)), NONE, np.int16)
    for p, y in enumerate(ys):
        for q, x in enumerate(xs):
            i, j = int((n - y) / la.PX), int((x - w) / la.PX)
            if i < la.HALF[0] or j < la.HALF[1] or i + la.HALF[0] >= rows or j + la.HALF[1] >= cols:
                continue
            t = la.trial(a, b, fa, fb, i, j)
            if t is not None and t["state"] == "trial":
                out[p, q] = int(round(np.clip(100 * t["k"], -32000, 32000)))
    # the best place of each window with a rise, and how round it is
    from pyproj import Transformer
    tr = Transformer.from_crs(f"EPSG:{epsg}", "EPSG:32645", always_xy=True)
    X, Y = np.meshgrid(xs, ys)
    e, m = tr.transform(X, Y)
    km = np.hypot(e - mss.C[0], m - mss.C[1]) / 1000
    real = la.when(s1).date() < mss.TEST_DAY <= la.when(s2).date()
    win = (((w + cols * la.PX - X) // 80000).astype(int) * 100 + ((n - Y) // 75000).astype(int))
    shapes = []
    for name, where in [(f"{c // 100}_{c % 100}", (win == c) & ~(real & (km <= 40))) for c in np.unique(win)] + ([("the patch", km <= 12)] if real else []):
        k = np.where(where, out, NONE)
        p, q = np.unravel_index(np.argmax(k), k.shape)
        if k[p, q] >= 100 * la.HIT:
            i, j = int((n - ys[p]) / la.PX), int((xs[q] - w) / la.PX)
            shapes.append([s1["id"], s2["id"], name, k[p, q] / 100, float(xs[q]), float(ys[p]), float(km[p, q]), *disc(around(a, b, i, j))])
    return dict(key=key, first=s1["id"], second=s2["id"], epsg=epsg, x0=float(xs[0]), y0=float(ys[0]), east_edge=w + cols * la.PX, north_edge=n, k=out, real=bool(real)), shapes


def run():
    groups, pairs = la.plan()
    frames = {k: la.frame(v) for k, v in groups.items() if v}
    jobs = [(k, a, b, None, frames[k]) for k, a, b in pairs if b["sun"] < 30]
    maps, meta, shapes = {}, [], []
    with cf.ProcessPoolExecutor(int(os.environ.get("WORKERS", 12))) as pool:
        for n, r in enumerate(pool.map(one, jobs)):
            if r is not None:
                g, s = r
                maps[f"k{len(meta)}"] = g.pop("k")
                meta.append(g)
                shapes += s
            if n % 20 == 19:
                print(n + 1, "of", len(jobs), dt.datetime.now().strftime("%H:%M:%S"), flush=True)
    np.savez_compressed(KEPT, meta=np.array(json.dumps(meta)), **maps)
    with open(ROUND, "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["first", "second", "window", "k", "x", "y", "km_from_patch", "share", "radius_km", "east_km", "north_km", "height_pct"])
        w.writerows([[v if isinstance(v, str) else f"{v:.4g}" if i not in (4, 5) else f"{v:.0f}" for i, v in enumerate(s)] for s in shapes])
    print(len(meta), "pairs,", len(shapes), "windows with a rise")


def result():
    from pyproj import Transformer
    z = np.load(KEPT)
    meta = json.loads(str(z["meta"]))
    rng = np.random.default_rng(1976)
    limit = 100 * la.HIT
    span = lambda half: np.arange(-half, half + 1)
    dy, dx = np.meshgrid(span(18) * 2.0, span(20) * 2.0, indexing="ij")              # the window of 80 by 75 km on the net of 2 km
    near, far = np.hypot(dx, dy) <= 8, np.hypot(dx, dy) > 20
    windows, targets, real = [], [], None
    for n, g in enumerate(meta):
        k = z[f"k{n}"].astype(np.int32)
        h, w = k.shape
        x, y = g["x0"] + FINE * np.arange(w), g["y0"] - FINE * np.arange(h)
        X, Y = np.meshgrid(x, y)
        e, m = Transformer.from_crs(f"EPSG:{g['epsg']}", "EPSG:32645", always_xy=True).transform(X, Y)
        km = np.hypot(e - mss.C[0], m - mss.C[1]) / 1000
        mine = g["real"] & (km <= 40)
        coarse = (np.round(X) % 10000 == 0) & (np.round(Y) % 10000 == 0)
        ok = k > NONE
        # 1: the windows of Test 5
        win = ((g["east_edge"] - X) // 80000).astype(int) * 100 + ((g["north_edge"] - Y) // 75000).astype(int)
        for c in np.unique(win):
            q = (win == c) & ok & ~mine
            if (q & coarse).sum() >= 10:
                windows.append((n, k[q & coarse].max() >= limit, k[q].max() >= limit))
        # 2: pretended targets
        pad = np.full((h + 36, w + 40), NONE, np.int32)
        pad[18:18 + h, 20:20 + w] = k

        def seen(i, j):
            q = pad[i:i + 37, j:j + 41]
            return float((q > NONE).mean()), bool((q[near] >= limit).any()), int(q[far].max()), int(q[near].max())
        for i, j in zip(*np.nonzero(ok & coarse)):
            if g["real"] and km[i, j] <= 80:
                continue
            targets.append((n, *seen(i, j)))
        if g["real"] and km.min() < 3 and "_151032_" in g["first"]:
            tx, ty = Transformer.from_crs(4326, f"EPSG:{g['epsg']}", always_xy=True).transform(G0[1], G0[0])
            i, j = np.unravel_index(np.argmin(np.hypot(X - tx, Y - ty)), X.shape)
            s = seen(i, j)
            real = dict(share_of_the_window_that_can=s[0], a_rise_within_8_km=s[1], highest_beyond_20_km_pct=s[2] / 100, highest_within_8_km_pct=s[3] / 100)

    def rate(rows, hit, among):
        """Share of 'hit' among the rows with 'among', with a 90 % range from drawing whole pairs again."""
        pairs = np.unique(rows[:, 0]).astype(int)
        t = np.array([[(among & (rows[:, 0] == p)).sum(), (hit & among & (rows[:, 0] == p)).sum()] for p in pairs])
        s = t[rng.integers(0, len(t), (4000, len(t)))].sum(1)
        r = s[:, 1] / np.maximum(s[:, 0], 1)
        return dict(cases=int(t[:, 1].sum()), of=int(t[:, 0].sum()), pairs=len(pairs), pairs_with_a_case=int((t[:, 1] > 0).sum()), rate=float(t[:, 1].sum() / t[:, 0].sum()), low=float(np.percentile(r, 5)), high=float(np.percentile(r, 95)))
    W, T = np.array(windows, float), np.array(targets, float)
    everything = np.ones(len(W), bool)
    out = dict(note="made after the verdict, not part of any rule", windows=dict(net_of_10_km=rate(W, W[:, 1] > 0, everything), net_of_2_km=rate(W, W[:, 2] > 0, everything)), our_window=real, targets={})
    quiet = T[:, 3] < limit
    for lowest in (0, 30, 45, 60, 70):
        out["targets"][str(lowest)] = rate(T, T[:, 2] > 0, quiet & (100 * T[:, 1] >= lowest))
    # what the odds become
    import verdict
    res, w = verdict.results(), verdict.rates()
    share = lambda o: o / (1 + o)
    rest = verdict.odds(res, 1.0, 1.0, 1.0) / json.loads((mss.ROOT / "results/test7_records.json").read_text())["number"]            # Tests 2, 3, 4, 6 and 8
    out["number_of_the_other_tests"] = rest
    out["replaces"] = w[2] / (verdict.P[0] * verdict.NUMBERS["test7"]["PASS"])
    out["strict_with_free_centre"] = share(verdict.odds(res, verdict.M[0], verdict.P[0], out["windows"]["net_of_2_km"]["rate"]))
    out["probability"] = {k: {("m_central" if m == verdict.M[0] else "m_low"): share(m * rest / v["rate"]) for m in verdict.M} for k, v in out["targets"].items() if v["cases"]}
    # 3: how round
    rows = list(csv.DictReader(open(ROUND)))
    own = max((r for r in rows if r["window"] == "the patch" and "_151032_" in r["first"]), key=lambda r: float(r["k"]))
    others = np.array([float(r["share"]) for r in rows if r["window"] != "the patch"])
    out["round"] = dict(patch={k: float(own[k]) for k in ("share", "radius_km", "height_pct")}, natural=len(others), median=float(np.median(others)), upper_5_pct=float(np.percentile(others, 95)), as_round=int((others >= float(own["share"])).sum()),
                        as_round_list=[{k: (r[k] if k in ("first", "second") else float(r[k])) for k in ("first", "second", "k", "share", "radius_km", "height_pct")} for r in rows if r["window"] != "the patch" and float(r["share"]) >= float(own["share"])])
    OUT.write_text(json.dumps(out, indent=1))
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    {"run": run, "result": result}[sys.argv[1]]()
