"""Test 8: was the patch there on 20 November 1976, three days after the test? (Addendum 2 of PREDICTIONS.md)

    python code/test8_kh9.py older     only the older frames against each other (used to try the program before the frame of 20 November was measured)
    python code/test8_kh9.py run       the whole test (data/derived/kh9_change.npz and kh9_places.json, then finish)
    python code/test8_kh9.py finish    only the numbers and the result, from these two files (results/test8_kh9.json)

Every frame is turned into a change map against Landsat (27 October 1976, west of the place -45 km against 28 October, the next path):
film = smooth curve of third degree of the Landsat brightness + trend of second degree along and first degree across the film, fitted on the
ground more than 14 km from the place (and from C) inside 80 km from west to east; the rest divided by the slope of the curve is the change in Landsat steps.
Measure 8b (Addendum 3) compares the frame of 20 November directly with Landsat and leaves a trend of third degree free.
Added for a point of the hostile review: 8b works on points of 240 m, all other strengths on blocks of 0.96 km, where the noise of the film counts less. The maps of C and of the other
places are kept in such blocks too (data/derived/kh9_blocks.npz), and 8b is given on them with trends of degree 0 to 4. This is not part of the rule."""
import json
import sys

import numpy as np

import kh9
import mss
import place

G = 240.0
NOV = "D3C1212-400951F009"
OLDER = ["D3C1212-100161A012", "D3C1212-100161F011", "D3C1212-300532A001", "D3C1212-300532A002"]          # the frame of 29 September cannot be lined up (cloud)
BOX = (mss.C[0] - 200160.0, mss.C[1] - 60000.0, mss.C[0] + 110160.0, mss.C[1] + 80160.0)
STEPS = list(range(-120, -25, 5)) + list(range(30, 75, 5))                    # places along the film, km from C
ROUGH = 1.5                                                                   # "as even": roughness of the ground at most 1.5 times that at C
BLOCK = 12                                                                    # 2.9 km
MAPS, TABLE, SMALL = mss.KEPT / "kh9_change.npz", mss.KEPT / "kh9_places.json", mss.KEPT / "kh9_blocks.npz"


def ground_pictures():
    """Landsat of 27 October (from 45 km west of C to the east) and of 28 October (west of that), 240 m."""
    def rows(names, k=4):
        a = [mss.average(mss.clean(mss.read(mss.ROOT / f"data/external/c2/LM02_L1TP_{n}_20200907_02_T2_B5.TIF", BOX)), k) for n in names]
        return np.where(np.isfinite(a[0]), a[0], a[1])
    return rows(("151032_19761027", "151031_19761027")), rows(("152032_19761028", "152031_19761028"))


def pattern(shape):
    """Change of 2 December against 27 October 1976 in Landsat steps, on the big grid; nan more than 22 km from C."""
    ref, dec = place.load(place.REF), place.load(place.DEC2)
    d = mss.change(dec, ref, mss.distance(ref.shape))[0]
    d = mss.average(d, 2)
    x, y = mss.axes(d.shape)
    out = np.full(shape, np.nan, np.float32)
    col, row = np.rint((x - BOX[0]) / G - 0.5).astype(int), np.rint((BOX[3] - y) / G - 0.5).astype(int)
    out[row, col] = np.where(np.hypot(x - mss.C[0], y - mss.C[1]) < 22000, d, np.nan)
    return out


def refit(cam, im, ref120, box, centre):
    """New smooth map for a place far from C, starting from the map found for the place before."""
    x, y = mss.axes(ref120.shape, box)
    B, OB = kh9.level(ref120)
    old, kh9.BOX = kh9.BOX, box
    try:
        for size, reach, tol in ((64, 25, 500), (48, 12, 300), (48, 8, 240)):
            m = kh9.tiles(kh9.on_ground(im, cam, x, y), B, OB, size, reach)
            good = m[(m[:, 4] > 0.25) & (m[:, 4] > 1.25 * m[:, 5])]
            if len(good) < 20:
                return None, 0.0
            cam.cor, ok, e = kh9.fit(cam, good, 2, tol)
    finally:
        kh9.BOX = old
    return cam, float(np.sqrt((e[ok] ** 2).mean()))


def film(im, cam, X, Y):
    """The frame on the 240 m grid: means of 4 by 4 samples, 60 m apart, each the mean of 5 by 5 film points."""
    out = []
    for dy in (-90, -30, 30, 90):
        for dx in (-90, -30, 30, 90):
            out.append(kh9.on_ground(im, cam, X + dx, Y + dy, smooth=5))
    a = np.stack(out)
    n = np.isfinite(a).sum(0)
    return np.where(n >= 8, np.where(np.isfinite(a), a, 0).sum(0) / np.maximum(n, 1), np.nan)


def clear(a, L):
    """Blocks of 2.9 km whose fine detail agrees with Landsat (correlation at least 0.5)."""
    x, y = mss.fine(L, 0.96, G), mss.fine(a, 0.96, G)
    out = np.zeros(a.shape, bool)
    for i in range(0, a.shape[0] - BLOCK + 1, BLOCK):
        for j in range(0, a.shape[1] - BLOCK + 1, BLOCK):
            p, q = x[i:i + BLOCK, j:j + BLOCK].ravel(), y[i:i + BLOCK, j:j + BLOCK].ravel()
            k = np.isfinite(p) & np.isfinite(q)
            if k.sum() >= 40 and p[k].std() > 0 and q[k].std() > 0 and np.corrcoef(p[k], q[k])[0, 1] >= 0.5:
                out[i:i + BLOCK, j:j + BLOCK] = True
    return out


def change(a, ok, L, u, v, where):
    """Change of one frame against Landsat in Landsat steps, and the scatter of the match."""
    lo, hi = np.nanpercentile(L[where & np.isfinite(L)], [1, 99])
    z = (np.clip(L, lo, hi) - (lo + hi) / 2) / ((hi - lo) / 2)
    T = np.stack([np.ones_like(z), z, z ** 2, z ** 3, u, u ** 2, v], -1)
    k = where & ok & np.isfinite(a) & np.isfinite(L) & (L > lo) & (L < hi)
    if k.sum() < 1500:
        return None, None
    A, b = T[k], a[k]
    good = np.ones(len(b), bool)
    for _ in range(6):
        s = np.linalg.lstsq(A[good], b[good], rcond=None)[0]
        e = b - A @ s
        good = np.abs(e) < 2.5 * e[good].std()
    slope = (s[1] + 2 * s[2] * z + 3 * s[3] * z ** 2) / ((hi - lo) / 2)
    usual = np.median(slope[k])
    slope = np.sign(usual) * np.maximum(np.abs(np.where(np.sign(slope) == np.sign(usual), slope, 0)), 0.4 * abs(usual))
    return np.where(ok & np.isfinite(a) & np.isfinite(L), (a - T @ s) / slope, np.nan), float(e[good].std() / abs(usual))


def one_place(q, L, pics, cams, P, X, Y, rough_only=False):
    r, rc = np.hypot(X - q[0], Y - q[1]) / 1000, np.hypot(X - mss.C[0], Y - mss.C[1]) / 1000
    al = kh9.Camera(kh9.frames()[NOV], (1920, 28600)).along
    u, v = ((X - q[0]) * al[0] + (Y - q[1]) * al[1]) / 40000, ((X - q[0]) * al[1] - (Y - q[1]) * al[0]) / 10000
    where = (np.abs(X - q[0]) < 40000) & (r > 14) & (rc > 14)
    maps, scatter, seen = {}, {}, {}
    direct = None
    for n in pics:
        a = film(pics[n], cams[n], X, Y)
        if q is not mss.C:
            a = np.where(rc > 14, a, np.nan)            # nothing of the patch itself at the other places
        if n == NOV:
            direct = change(a, np.isfinite(a), L, u, v, where)[0]
        good = clear(a, L)
        d, sc = change(a, good, L, u, v, where)
        seen[n] = [float(np.isfinite(a)[r < 10].mean()), float((good & np.isfinite(a))[r < 10].sum() / max(np.isfinite(a)[r < 10].sum(), 1))]
        if d is not None:
            maps[n], scatter[n] = d, sc
    return dict(r=r, maps=maps, scatter=scatter, seen=seen, direct=direct)


def strength3(d, p, q, X, Y):
    """Measure 8b: slope on the pattern with a free trend of third degree, points beyond 4 robust standard deviations left out."""
    x, y = (X - q[0]) / 22000, (Y - q[1]) / 22000
    k = (np.hypot(x, y) < 1) & np.isfinite(d) & np.isfinite(p)
    if k.sum() < 600:
        return float("nan"), int(k.sum())
    m = np.median(d[k])
    k &= np.abs(d - m) < 4 * 1.4826 * np.median(np.abs(d[k] - m))
    A = np.stack([p[k]] + [x[k] ** i * y[k] ** j for i in range(4) for j in range(4 - i)], 1)
    return float(np.linalg.lstsq(A, d[k], rcond=None)[0][0]), int(k.sum())


def small(d, p, i, j):
    """A change map and the pattern in blocks of 0.96 km around the point (i, j), 24 km each way."""
    return [mss.average(np.pad(m, 100, constant_values=np.nan)[i + 1:i + 201, j + 1:j + 201], 4) for m in (d, p)]


def on_blocks(d, p, degree):
    """As strength3, on blocks and with a free trend of the given degree."""
    x = (np.arange(50) - 24.5) * 0.96 / 22
    x, y = np.meshgrid(x, -x)
    k = (np.hypot(x, y) < 1) & np.isfinite(d) & np.isfinite(p)
    if k.sum() < 40:
        return float("nan")
    m = np.median(d[k])
    k &= np.abs(d - m) < 4 * 1.4826 * np.median(np.abs(d[k] - m))
    A = np.stack([p[k]] + [x[k] ** i * y[k] ** j for i in range(degree + 1) for j in range(degree + 1 - i)], 1)
    return float(np.linalg.lstsq(A, d[k], rcond=None)[0][0])


def strength(d, p, r):
    k = (r < 22) & np.isfinite(d) & np.isfinite(p)
    if k.sum() < 600:
        return float("nan"), int(k.sum())
    return float(np.polyfit(p[k], d[k], 1)[0]), int(k.sum())


def contrast(d, L, r):
    i, o = (r < 10) & np.isfinite(d), (r >= 14) & (r < 22) & np.isfinite(d)
    return float(100 * (d[i].mean() - d[o].mean()) / np.nanmean(L[r < 10])) if i.sum() > 100 and o.sum() > 100 else float("nan")


def roughness(L, q, held, X, Y):
    r = np.hypot(X - q[0], Y - q[1])
    w = held & (r < 22000)
    k = w & np.isfinite(L)
    if k.sum() < 0.8 * w.sum() or w.sum() < 2000:
        return None
    x, y = (X[k] - q[0]) / 22000, (Y[k] - q[1]) / 22000
    A = np.stack([np.ones_like(x), x, y, x * x, x * y, y * y], 1)
    return float(100 * (L[k] - A @ np.linalg.lstsq(A, L[k], rcond=None)[0]).std() / L[k].mean())


def main(what):
    east, west = ground_pictures()
    X, Y = mss.axes(east.shape, BOX)
    P = pattern(east.shape)
    names = OLDER if what == "older" else OLDER + [NOV]
    pics = {n: kh9.picture(n) for n in names}
    home = {n: kh9.camera(n, pics[n]) for n in names}
    # at C
    c = one_place(mss.C, east, pics, home, P, X, Y)
    ic, jc = (int(q) for q in np.unravel_index(np.argmin(c["r"]), c["r"].shape))
    kept = {"0": np.stack(small(c["direct"], P, ic, jc))}
    pairs = []
    for i, a in enumerate(OLDER):
        for b in OLDER[i + 1:]:
            s, n = strength(c["maps"][b] - c["maps"][a], P, c["r"])
            pairs.append(dict(first=a, second=b, strength=s, points=n, contrast_pct=contrast(c["maps"][b] - c["maps"][a], east, c["r"])))
    spread_old = float(np.sqrt(np.nanmean([p["strength"] ** 2 for p in pairs])))
    for n in names:
        print(n, "seen, clear within 10 km:", [round(x, 2) for x in c["seen"][n]], "scatter %.2f steps" % c["scatter"][n])
    for p in pairs:
        print("  ", p["first"][8:], p["second"][8:], "s = %+.2f, K = %+.1f %%, %d points" % (p["strength"], p["contrast_pct"], p["points"]))
    print("spread between the older frames %.2f" % spread_old)
    if what == "older":
        return
    old = np.stack([c["maps"][n] for n in OLDER])
    count = np.isfinite(old).sum(0)
    before = np.where(count > 0, np.where(np.isfinite(old), old, 0).sum(0) / np.maximum(count, 1), np.nan)
    D = c["maps"][NOV] - before
    npts = strength(D, P, c["r"])[1]
    # the pattern moved along the film
    al = home[NOV].along
    col, row = home[NOV].pixel(X, Y)
    x0, x1, y0, y1 = kh9.edges(pics[NOV])
    held = (col >= x0) & (col <= x1) & (row >= y0) & (row <= y1)
    r0 = roughness(east, mss.C, held, X, Y)
    places, cams = [], {}
    for side in (-1, 1):
        cam = {n: kh9.camera(n, pics[n]) for n in names}
        for d in sorted((d for d in STEPS if d * side > 0), key=abs):
            q = (mss.C[0] + d * 1000 * al[0], mss.C[1] + d * 1000 * al[1])
            L = west if d <= -50 else east
            rough = roughness(L, q, held, X, Y)
            rec = dict(km=d, roughness_pct=rough)
            places.append(rec)
            box = (q[0] - 52080.0, q[1] - 40080.0, q[0] + 52080.0, q[1] + 40080.0)
            ref120 = np.where(True, *[mss.average(mss.clean(mss.read(mss.ROOT / f"data/external/c2/LM02_L1TP_{n}_20200907_02_T2_B5.TIF", box)), 2) for n in (("152032_19761028",) if d <= -50 else ("151032_19761027",))] * 2)
            other = mss.average(mss.clean(mss.read(mss.ROOT / f"data/external/c2/LM02_L1TP_{'152031_19761028' if d <= -50 else '151031_19761027'}_20200907_02_T2_B5.TIF", box)), 2)
            ref120 = np.where(np.isfinite(ref120), ref120, other)
            use = {}
            for n in names:
                if cam[n] is None:
                    continue
                new, rms = refit(cam[n], pics[n], ref120, box, q)
                cam[n] = new
                if new is not None:
                    use[n] = rms
            rec["rms_m"] = use
            if rough is None or rough > ROUGH * r0 or NOV not in use:
                rec["why_not"] = "ground not covered by Landsat" if rough is None else ("rougher ground" if rough > ROUGH * r0 else "not lined up")
                continue
            o = one_place(q, L, {n: pics[n] for n in use}, {n: cam[n] for n in use}, P, X, Y)
            cols, rows_ = int(round((q[0] - mss.C[0]) / G)), int(round(-(q[1] - mss.C[1]) / G))
            pq = np.full_like(P, np.nan)
            yy, xx = np.where(np.isfinite(P))
            k = (yy + rows_ >= 0) & (yy + rows_ < P.shape[0]) & (xx + cols >= 0) & (xx + cols < P.shape[1])
            pq[yy[k] + rows_, xx[k] + cols] = P[yy[k], xx[k]]
            rec["direct_strength"], rec["direct_contrast_pct"] = strength3(o["direct"], pq, q, X, Y)[0], contrast(o["direct"], L, o["r"])
            rec["direct_strength_constant"] = strength(o["direct"], pq, o["r"])[0]
            kept[str(d)] = np.stack(small(o["direct"], pq, ic + rows_, jc + cols))
            olds = [o["maps"][n] for n in OLDER if n in o["maps"]]
            if NOV not in o["maps"] or not olds:
                rec["why_not"] = "no older frame"
                continue
            olds = np.stack(olds)
            cnt = np.isfinite(olds).sum(0)
            dq = o["maps"][NOV] - np.where(cnt > 0, np.where(np.isfinite(olds), olds, 0).sum(0) / np.maximum(cnt, 1), np.nan)
            sq, nq = strength(dq, pq, o["r"])
            if nq < 0.6 * npts:
                rec["why_not"] = f"only {nq} points"
                continue
            rec.update(strength=sq, points=nq, contrast_pct=contrast(dq, L, o["r"]))
    np.savez_compressed(MAPS, nov=D.astype(np.float32), direct=c["direct"].astype(np.float32), before=before.astype(np.float32), pattern=P, landsat=east.astype(np.float32), box=np.array(BOX))
    np.savez_compressed(SMALL, **{f"km_{k}": v.astype(np.float32) for k, v in kept.items()})
    TABLE.write_text(json.dumps(dict(pairs=pairs, places=places, scatter_steps=c["scatter"], inner_circle_seen=c["seen"][NOV][0], clear_share=c["seen"][NOV][1], roughness_at_C_pct=r0), indent=1))
    finish()


def finish():
    """The numbers at C from the change maps, the errors from the table of the other places, and the result by the rules."""
    z, t = np.load(MAPS), json.loads(TABLE.read_text())
    D, direct, P, east = (z[k].astype(float) for k in ("nov", "direct", "pattern", "landsat"))
    X, Y = mss.axes(D.shape, BOX)
    r = np.hypot(X - mss.C[0], Y - mss.C[1]) / 1000
    pairs, places = t["pairs"], t["places"]
    s, npts = strength(D, P, r)
    K = contrast(D, east, r)
    s3, n3 = strength3(direct, P, mss.C, X, Y)
    s1, K1 = strength(direct, P, r)[0], contrast(direct, east, r)
    spread_old = float(np.sqrt(np.nanmean([p["strength"] ** 2 for p in pairs])))
    used = [p for p in places if np.isfinite(p.get("strength", np.nan))]
    spread_places = float(np.sqrt(np.mean([p["strength"] ** 2 for p in used]))) if used else float("nan")
    err = float(np.nanmax([spread_old, spread_places]))
    seen, share_clear = t["inner_circle_seen"], t["clear_share"]
    line = json.loads(kh9.OUT.read_text())[NOV]
    if not line["lined_up"] or share_clear < 0.5:
        res = "NO DATA"
    elif s >= 0.5 and s >= 3 * err:
        res = "PASS"
    elif s < 0.25 and s + 2 * err < 0.5:
        res = "FAIL"                        # holds only if the blind look names no new mark within 12 km of C, see check()
    else:
        res = "UNCLEAR"
    direct = [p for p in places if np.isfinite(p.get("direct_strength", np.nan))]
    err3 = float(np.sqrt(np.mean([p["direct_strength"] ** 2 for p in direct])))
    err1 = float(np.sqrt(np.mean([p["direct_strength_constant"] ** 2 for p in direct])))
    res3 = "there" if s3 >= 0.5 and s3 >= 3 * err3 else ("not there" if s3 < 0.25 and s3 + 2 * err3 < 0.5 else "unclear")
    second = dict(strength=s3, error=err3, points=n3, places=len(direct), highest_at_a_place=float(max(abs(p["direct_strength"]) for p in direct)), result=res3,
                  with_a_constant=dict(strength=s1, error=err1, contrast_pct=K1, contrast_error_pct=float(np.sqrt(np.nanmean([p["direct_contrast_pct"] ** 2 for p in direct])))))
    # not part of the rule: 8b on blocks of 0.96 km, as all other strengths, with free trends of degree 0 to 4
    b = np.load(SMALL)
    second["on_blocks_of_1_km"] = {}
    for degree in range(5):
        others = [on_blocks(*b[k], degree) for k in b.files if k != "km_0" and k[3:] in {str(p["km"]) for p in direct}]
        second["on_blocks_of_1_km"][str(degree)] = dict(strength=on_blocks(*b["km_0"], degree), error=float(np.sqrt(np.mean(np.square(others)))), places=len(others), highest_elsewhere=float(np.max(np.abs(others))))
    out = dict(measure_8b=second, result_for_verdict="FAIL" if res3 == "not there" else res, strength=s, points=npts, contrast_pct=K, error=err, spread_older_frames=spread_old, spread_places=spread_places, places_used=len(used), inner_circle_seen=seen, clear_share=share_clear, scatter_steps=t["scatter_steps"],
               pairs=pairs, places=places, roughness_at_C_pct=t["roughness_at_C_pct"], result=res, key_number=f"s = {s:+.2f} ± {err:.2f} (2 December = 1), contrast {K:+.1f} %, {100 * seen:.0f} % of the inner circle seen")
    (mss.ROOT / "results/test8_kh9.json").write_text(json.dumps(out, indent=1))
    for p in places:
        print("  place %+4d km" % p["km"], "roughness", None if p["roughness_pct"] is None else round(p["roughness_pct"], 1), p.get("why_not") or "s = %+.2f, K = %+.1f %%, %d points" % (p["strength"], p["contrast_pct"], p["points"]), "8b %+.2f" % p.get("direct_strength", np.nan), {k[8:]: round(v) for k, v in p["rms_m"].items()})
    print("8b:", second)
    print("Test 8:", res, out["key_number"], "; spread of", len(used), "places %.2f, of older frames %.2f" % (spread_places, spread_old))


if __name__ == "__main__":
    finish() if sys.argv[1] == "finish" else main(sys.argv[1])
