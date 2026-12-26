"""Checks made after the verdict, for points of the two hostile reviews. None of them is part of a rule and none counts in the verdict.

    python code/after.py          results/after.json, from the pictures kept in the repository
    python code/after.py film     results/spot_film.json, needs the film originals

  small_disc   the small bright disc at the target on 10 October 1976, two weeks after a small air test there: how it stands out on every date
  plain        how much other places of the same plain changed between two successive clear pictures, by the main measure with a free centre
  centre       where the middle of the patch is and how large it is, with an error, against three different "before" pictures
  colours      a brightening by the same share in all bands (ground that dries) beside silt and snow, with the numbers of Test 4
  dark_ground  did dark ground gain more than bright ground, as dust would make it, and not ground that dries? The same on the control dates
  late_1978    all four dates of Test 3c, how much of the ground they show, and the same ground on the other dates"""
import datetime as dt
import json
import sys
import warnings

import numpy as np
from scipy import ndimage as ndi
from scipy.optimize import minimize
from scipy.signal import fftconvolve

import mss
import place

warnings.simplefilter("ignore", RuntimeWarning)
R = mss.ROOT / "results"
G0_LAT, G0_LON = 40.786675, 89.726231
PX = place.PX / 1000
load = lambda n: json.loads((R / f"{n}.json").read_text())


def g0():
    from pyproj import Transformer
    return np.array(Transformer.from_crs(4326, 32645, always_xy=True).transform(G0_LON, G0_LAT))


def pictures():
    """Every usable picture in steps of 27 October 1976, matched on the ground more than 22 km from C."""
    use = {x["id"]: x for x in load("place")["scenes"]}
    ref = place.load(place.REF)
    r = mss.distance(ref.shape)
    names = [n for n, x in use.items() if x["usable"] or n == place.REF]
    maps = {n: ref if n == place.REF else mss.change(place.load(n), ref, r)[0] + ref for n in names}
    control = [n for n in names if use[n]["group"] == "control" and (use[n]["seen"] or 0) > 0.2]
    return use, ref, r, maps, control


def mean(a, k, least):
    """Mean of the finite points under a kernel of ones around every point; nan where less than the share 'least' is seen."""
    f = np.isfinite(a).astype(float)
    n = fftconvolve(f, k, "same")
    return np.where(n > least * k.sum(), fftconvolve(np.where(f > 0, a, 0), k, "same") / np.maximum(n, 1), np.nan)


def small_disc(use, ref, maps, control):
    """Mean within 1.9 km of a place minus the mean at 2.3 to 3.3 km from it, against the median of the control dates of other years. The same at other places of ground
    that is at most 1.5 times as rough, 5 to 30 km from the target, on a net of 0.96 km: how many reach as much?"""
    G0 = g0()
    g = mss.distance(ref.shape, G0)
    i, j = np.unravel_index(np.argmin(g), g.shape)
    m = 30
    y, x = np.mgrid[-m:m + 1, -m:m + 1] * PX
    q = np.hypot(x, y)
    inner, ring = (q < 1.9).astype(float), ((q >= 2.3) & (q < 3.3)).astype(float)
    level = mean(ref, inner + ring, 0.3)
    net = np.zeros(ref.shape, bool)
    net[::8, ::8] = True
    rows = []
    for n in sorted(maps, key=lambda n: use[n]["time"]):
        year = use[n]["time"][:4]
        base = np.nanmedian(np.stack([maps[k] for k in control if use[k]["time"][:4] != year]), 0)
        d = maps[n] - base
        v = 100 * (mean(d, inner, 0.75) - mean(d, ring, 0.5)) / level
        if not np.isfinite(v[i, j]):
            continue
        l0, sq = mean(base, inner + ring, 0.3), mean(base ** 2, inner + ring, 0.3)
        rough = np.sqrt(np.maximum(sq - l0 ** 2, 0)) / l0
        o = v[net & np.isfinite(v) & (g > 5) & (g < 30) & (rough < 1.5 * rough[i, j])]
        rows.append(dict(id=n, date=use[n]["time"][:10], step_pct=float(v[i, j]), places=len(o), scatter_pct=float(o.std()), higher=int((o >= v[i, j]).sum()), detail=use[n].get("texture") if n != place.REF else 1.0))
    # the disc that fits best on 10 October 1976: centre, radius, height
    n = next(k for k in maps if k[10:25] == "152032_19761010")
    base = np.nanmedian(np.stack([maps[k] for k in control if not use[k]["time"].startswith("1976")]), 0)
    x, y = mss.axes(ref.shape)
    fit = disc_fit(100 * (maps[n] - base) / np.nanmean(ref[g < 5]), (x - G0[0]) / 1000, (y - G0[1]) / 1000, reach=6.0, radii=(1.2, 1.6, 2.0, 2.4, 2.8, 3.4), shifts=np.arange(-2.4, 2.5, 0.8), edge=0.12, block=1.0)
    fit["km_from_the_target"] = float(np.hypot(*fit["centre_km"]))
    fit["effect_on_the_main_contrast_pct"] = fit["height_pct"] * (fit["radius_km"] / mss.INNER) ** 2       # its share of the inner circle, times its height
    return dict(test_before="1976-09-26", days_after_that_test=(dt.date(1976, 10, 10) - dt.date(1976, 9, 26)).days, dates=rows, disc_of_10_october=fit)


def disc_fit(d, u, v, reach, radii, shifts, edge, block, draws=60, seed=1976):
    """A disc with free centre, radius and height on a sloping plane, by least squares; errors from drawing square blocks again."""
    k = (np.hypot(u, v) < reach) & np.isfinite(d)
    U, V, Z = u[k], v[k], d[k]

    def cost(p, w=None):
        q = 1 / (1 + np.exp(np.clip((np.hypot(U - p[0], V - p[1]) - p[2]) / edge, -60, 60)))
        A, b = np.stack([q, np.ones_like(U), U, V], 1), Z
        if w is not None:
            A, b = A * w[:, None], b * w
        c = np.linalg.lstsq(A, b, rcond=None)[0]
        return ((b - A @ c) ** 2).sum(), c[0]
    grid = [(a, b, c) for a in shifts for b in shifts for c in radii]
    start = grid[int(np.argmin([cost(p)[0] for p in grid]))]

    def search(w, p):
        step = 0.3 * radii[0]                  # a start of zero would else give a simplex without width
        first = np.array([p, [p[0] + step, p[1], p[2]], [p[0], p[1] + step, p[2]], [p[0], p[1], p[2] + step]])
        return minimize(lambda q: cost(q, w)[0], p, method="Nelder-Mead", options=dict(xatol=0.01, fatol=1e-3, maxiter=300, initial_simplex=first))
    best = search(None, start)
    A0 = np.stack([np.ones_like(U), U, V], 1)
    flat = ((Z - A0 @ np.linalg.lstsq(A0, Z, rcond=None)[0]) ** 2).sum()
    cell = np.unique((np.floor((U + 100) / block) * 1000 + np.floor((V + 100) / block)).astype(int), return_inverse=True)[1]
    rng, n = np.random.default_rng(seed), cell.max() + 1
    drawn = np.array([search(w, best.x).x for w in (np.sqrt(np.bincount(rng.integers(0, n, n), minlength=n)[cell].astype(float)) for _ in range(draws))])
    return dict(centre_km=[float(best.x[0]), float(best.x[1])], radius_km=float(best.x[2]), height_pct=float(cost(best.x)[1]), explains=float(1 - best.fun / flat), centre_error_km=[float(s) for s in drawn[:, :2].std(0)], radius_error_km=float(drawn[:, 2].std()))


def centre(use, ref, r, maps, control):
    """The flat disc that fits the change map best within 24 km of C, in blocks of 0.96 km."""
    x, y = mss.axes(ref.shape)
    G0 = g0()
    u, v = place.coarse(((x - mss.C[0]) / 1000).astype(np.float32)), place.coarse(((y - mss.C[1]) / 1000).astype(np.float32))
    level = np.nanmean(ref[r < 10])
    name = lambda key: next(k for k in maps if k[10:25] == key)
    typical = np.nanmedian(np.stack([maps[k] for k in control]), 0)
    late = np.nanmedian(np.stack([maps[k] for k in control if use[k]["time"].startswith("1976-10")]), 0)
    out = {}
    for label, a, b in (("2 December against 27 October 1976", name("151032_19761202"), ref), ("2 December against the median of October 1976", name("151032_19761202"), late), ("2 December against the median of all control dates", name("151032_19761202"), typical)):
        f = disc_fit(place.coarse(100 * (maps[a] - b) / level), u, v, reach=24.0, radii=(8.0, 10.0, 12.0, 14.0), shifts=np.arange(-6, 6.1, 2.0), edge=0.5, block=4.0)
        f["km_from_C"] = float(np.hypot(*f["centre_km"]))
        f["km_from_the_target"] = float(np.hypot(f["centre_km"][0] - (G0[0] - mss.C[0]) / 1000, f["centre_km"][1] - (G0[1] - mss.C[1]) / 1000))
        out[label] = f
    return out


def plain(use, ref, r, maps):
    """The main measure (circle of 10 km against the ring of 14 to 22 km) with a free centre within 20 km of C, between successive clear pictures. Clear ground only."""
    k = 4                                                         # points of 480 m
    px = PX * k
    m = int(22 / px) + 1
    y, x = np.mgrid[-m:m + 1, -m:m + 1] * px
    q = np.hypot(x, y)
    inner, ring = (q < mss.INNER).astype(float), ((q >= mss.RING[0]) & (q < mss.RING[1])).astype(float)
    rc = mss.average(r.astype(np.float32), k)
    X, Y = mss.axes(rc.shape)
    clear = {n: mss.average(np.where(place.blocks(place.load(n), ref)[0], maps[n], np.nan), k) for n in maps if n != place.REF}
    clear[place.REF] = mss.average(ref, k)
    days = {}
    for n in maps:
        days.setdefault(use[n]["time"][:10], []).append(n)
    level = np.nanmean(ref[r < 10])
    day_map = {d: np.nanmean(np.stack([clear[n] for n in v]), 0) for d, v in days.items()}
    good = [d for d in sorted(day_map) if (np.isfinite(day_map[d]) & (rc < 20)).sum() >= 0.5 * (rc < 20).sum()]
    rows = []
    for a, b in zip(good[:-1], good[1:]):
        gap = (dt.date.fromisoformat(b) - dt.date.fromisoformat(a)).days
        if gap <= 1 or gap > 400:
            continue
        d = day_map[b] - day_map[a]
        k_ = np.isfinite(d) & (rc > mss.FAR)
        d = d - np.median(d[k_]) if k_.sum() > 300 else d
        c = 100 * (mean(d, inner, 0.5) - mean(d, ring, 0.5)) / level
        c[rc > 20] = np.nan
        if not np.isfinite(c).any():
            continue
        here = float(c.flat[np.argmin(rc)])
        row = dict(first=a, second=b, at_C_pct=here if np.isfinite(here) else None)
        for word, i in (("highest", np.nanargmax(c)), ("lowest", np.nanargmin(c))):
            row[word] = dict(pct=float(c.flat[i]), km_from_C=float(rc.flat[i]), east_km=float((X.flat[i] - mss.C[0]) / 1000), north_km=float((Y.flat[i] - mss.C[1]) / 1000))
        rows.append(row)
    # the pairs in which the patch itself comes or goes are left out: there the main measure at C changes by the 6.2 % of the rules or more
    other = [q for q in rows if abs(q["at_C_pct"] or 0) < 6.2]
    top, low = max(other, key=lambda q: q["highest"]["pct"]), min(other, key=lambda q: q["lowest"]["pct"])
    return dict(pairs=rows, natural_pairs=len(other), at_the_limit=sum(max(q["highest"]["pct"], -q["lowest"]["pct"]) >= 6.2 for q in other),
                highest=dict(first=top["first"], second=top["second"], **top["highest"]), lowest=dict(first=low["first"], second=low["second"], **low["lowest"]))


def colours():
    import test4_snow as t4
    t, kept = load("test4_snow"), json.loads(t4.CONTROLS.read_text())["controls"]
    ground, silt = np.array(t["ground"]), np.array(t["silt"])
    out = {}
    for day, x in t["dates"].items():
        m = np.array(list(kept[day].values()))
        s = np.cov(m.T)
        inv = np.linalg.inv(0.5 * s + 0.5 * np.diag(np.diag(s)))
        d = np.array(x["change"])
        out[day] = {k: dict(share=f[0], chi2=f[1]) for k, f in (("the same share in all bands", t4.fit(d, ground, inv)), ("silt", t4.fit(d, silt - ground, inv)))}
    return out


def dark_ground(use, ref, r):
    """How the later brightness follows the earlier one, block by block (0.48 km): the slope within 10 km of C over the slope on equally bright ground more than 22 km away.
    A share of dust over everything pulls all ground towards one brightness and gives less than 1, drying gives more than 1."""
    X, rb = mss.average(ref, 4), mss.average(r.astype(np.float32), 4)

    def slope(k, Y):
        x, y = X[k] - X[k].mean(), Y[k] - Y[k].mean()
        return (x @ y) / (x @ x)
    out = {}
    for n, x in use.items():
        if n == place.REF or not x["usable"] or not (x["seen"] or 0) > 0.6 or x["clear_within_12km"] <= 0.5 or not (x["group"] == "control" or n == place.DEC2):
            continue
        Y = mss.average(place.load(n), 4)
        ok = np.isfinite(X) & np.isfinite(Y)
        i = ok & (rb < mss.INNER)
        lo, hi = np.percentile(X[i], [1, 99])
        out[x["time"][:10]] = float(slope(i, Y) / slope(ok & (rb > mss.FAR) & (X > lo) & (X < hi), Y))
    c = [v for d, v in out.items() if d != "1976-12-02"]
    return dict(december=out["1976-12-02"], control_dates=len(c), control_mean=float(np.mean(c)), control_scatter=float(np.std(c, ddof=1)))


def late_1978(use, ref, r):
    """All dates of Test 3c. The picture of 22 November 1978 holds only the northern edge of the ground: how strong is the pattern on that same ground on the other dates?"""
    res = load("place")
    ids = [x["id"] for x in res["test3c"]]
    share = lambda n: float((np.isfinite(place.load(n)) & (r < 12)).sum() / (r < 12).sum())
    out = dict(dates={use[n]["time"][:10] + (" " + n[13:16] if sum(use[k]["time"][:10] == use[n]["time"][:10] for k in ids) > 1 else ""): dict(id=n, sun=use[n]["sun"], strength=use[n]["strength"], error=use[n]["strength_error"], clear_share=use[n]["clear_within_12km"], ground_in_the_picture=share(n)) for n in ids})
    maps = {}
    for n, x in use.items():
        a = place.load(n)
        if a is None or not x["usable"] and n != place.REF or x.get("strength") is None or not np.isfinite(x["strength"]):
            continue
        big = np.ones(a.shape, bool) if n == place.REF else place.blocks(a, ref)[0]
        g, b, _ = mss.line(a, ref, (r > mss.FAR) & big)
        maps[n] = place.coarse(np.where(big, (a - b) / g, np.nan))
    control = [n for n in maps if use[n]["group"] == "control"]
    zone = np.isfinite(maps[next(n for n in ids if use[n]["time"].startswith("1978-11-22"))]) & (place.coarse(r) < 22)

    def composite(day):
        return np.nanmedian(np.stack([maps[n] for n in control if use[n]["time"][:10] != day]), 0)
    same = {}
    for n in sorted(maps, key=lambda n: use[n]["time"]):
        day = use[n]["time"][:10]
        k = zone & np.isfinite(maps[n])
        if n == place.DEC2 or k.sum() < 0.6 * zone.sum() or day in same and k.sum() <= same[day]["blocks"]:
            continue
        base = composite(day)
        same[day] = dict(sun=use[n]["sun"], strength=place.strength(maps[n] - base, maps[place.DEC2] - base, zone), blocks=int(k.sum()))
    out["on_the_ground_of_22_november_1978"] = same
    return out


def film():
    """Was the small disc there before the test of 26 September? The film of 11 September 1976 against the typical Landsat picture, and two films of 1977 beside it."""
    import kh9
    import kh9_marks
    use, ref, r, maps, control = pictures()
    lines, frames = json.loads(kh9_marks.LINE.read_text()), json.loads(kh9_marks.LIST.read_text())
    G0 = g0()
    x, y = mss.axes(ref.shape)
    u, v, g = (x - G0[0]) / 1000, (y - G0[1]) / 1000, mss.distance(ref.shape, G0)
    typical = np.nanmedian(np.stack([maps[n] for n in control if not use[n]["time"].startswith("1976-10")]), 0)
    m = 32
    yy, xx = np.mgrid[-m:m + 1, -m:m + 1] * PX
    q = np.hypot(xx, yy)
    i, j = np.unravel_index(np.argmin(g), g.shape)
    kernels = {"whole circle": [(q < 1.9) / (q < 1.9).sum() - ((q >= 2.3) & (q < 3.3)) / ((q >= 2.3) & (q < 3.3)).sum()]}

    def strips(deg, west):
        """The same measure strip by strip along the film's bands, so that a band adds nothing; strips more than 'west' km west of the target can be left out."""
        a = np.radians(deg)
        across, K = np.rint((xx * np.cos(a) + yy * np.sin(a)) / PX).astype(int), np.zeros_like(q)
        for s in range(-15, 16):
            p, o = (across == s) & (q < 1.9), (across == s) & (q >= 2.3) & (q < 3.8)
            if s * PX >= west and p.sum() >= 6 and o.sum() >= 6:
                K += p.sum() * (p / p.sum() - o / o.sum())
        return K / K[K > 0].sum()

    def against(a):
        """Film against the typical picture, in percent of the ground: a curve of the brightness and a trend of second degree over 25 km are taken out."""
        k = np.isfinite(a) & np.isfinite(typical) & (g < 25) & (g > 2.8)
        lo, hi = np.nanpercentile(typical[k], [2, 98])
        k &= (typical > lo) & (typical < hi)
        t = typical / np.nanmean(typical[k]) - 1
        T = [np.ones_like(t), t, t * t] + [(u / 25) ** p * (v / 25) ** s for p in range(3) for s in range(3 - p) if p + s]
        A, b = np.stack([z[k] for z in T], 1), a[k] / np.nanmean(a[k])
        good = np.ones(len(b), bool)
        for _ in range(6):
            c = np.linalg.lstsq(A[good], b[good], rcond=None)[0]
            e = b - A @ c
            good = np.abs(e) < 2.5 * e[good].std()
        d = 100 * (a / np.nanmean(a[k]) - sum(p * z for p, z in zip(c, T))) / np.maximum(c[1] + 2 * c[2] * t, 0.4 * c[1])
        return np.where((typical > lo) & (typical < hi), d, np.nan)
    out = {}
    for f, deg in (("D3C1212-300532A002", 13), ("D3C1213-300528A006", 10), ("D3C1213-100148A001", 4)):
        im = kh9.picture(f)
        cam = kh9.Camera(frames[f], im.shape, lines[f]["correction"])
        a = np.nanmean(np.stack([kh9.on_ground(im, cam, x + dx, y + dy, smooth=5).astype(float) for dx in (-40, 0, 40) for dy in (-40, 0, 40)]), 0)
        kh9.KEPT.clear()
        d = against(a)
        d = np.where(np.isfinite(d), d, ndi.generic_filter(d, np.nanmedian, 5))
        row = {}
        for word, K in (("whole circle", kernels["whole circle"][0]), ("strip by strip", strips(deg, -9)), ("strip by strip, without the bright band", strips(deg, -0.9))):
            ok = np.isfinite(d)
            lost = fftconvolve((~ok).astype(float), (np.abs(K) > 0)[::-1, ::-1].astype(float), "same")
            s = np.where(lost < 25, fftconvolve(np.where(ok, d, 0), K[::-1, ::-1], "same"), np.nan)
            net = np.zeros(s.shape, bool)
            net[::8, ::8] = True
            o = s[net & np.isfinite(s) & (g > 5) & (g < 22)]
            row[word] = dict(step_pct=float(s[i, j]), scatter_pct=float(o.std()), places=len(o))
        out[lines[f]["date"].replace("/", "-")] = dict(frame=f, **row)
        print(f, row, flush=True)
    (R / "spot_film.json").write_text(json.dumps(out, indent=1))


def main():
    use, ref, r, maps, control = pictures()
    out = dict(note="made after the verdict, for points of the hostile reviews; not part of any rule")
    out["small_disc"] = small_disc(use, ref, maps, control)
    out["centre"] = centre(use, ref, r, maps, control)
    out["plain"] = plain(use, ref, r, maps)
    out["colours"] = colours()
    out["dark_ground"] = dark_ground(use, ref, r)
    out["late_1978"] = late_1978(use, ref, r)
    (R / "after.json").write_text(json.dumps(out, indent=1))
    for x in out["small_disc"]["dates"]:
        print("disc", x["date"], f"{x['step_pct']:+.1f} % others {x['places']} scatter {x['scatter_pct']:.1f} higher {x['higher']} detail {x['detail']:.2f}")
    print(out["small_disc"]["disc_of_10_october"])
    for k, x in out["centre"].items():
        print(k, x)
    for x in out["plain"]["pairs"]:
        print("plain", x["first"], x["second"], "C not seen" if x["at_C_pct"] is None else f"C {x['at_C_pct']:+.1f}", *(f"{w} {x[w]['pct']:+.1f} at {x[w]['km_from_C']:.1f} km ({x[w]['east_km']:+.0f}, {x[w]['north_km']:+.0f})" for w in ("highest", "lowest")))
    print({k: v for k, v in out["plain"].items() if k != "pairs"})
    print(json.dumps(out["colours"], indent=0))
    print("dark ground", out["dark_ground"])
    print(json.dumps(out["late_1978"]["dates"], indent=0))
    for d, x in out["late_1978"]["on_the_ground_of_22_november_1978"].items():
        print("north", d, f"sun {x['sun']:.1f} s {x['strength']:+.2f} blocks {x['blocks']}")


if __name__ == "__main__":
    film() if sys.argv[1:] == ["film"] else main()
