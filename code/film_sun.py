"""A check made after Test 8, not part of any rule: how high was the sun in the KH-9 picture of 20 November 1976?

    python code/film_sun.py fetch      four tiles of the free Copernicus height model (150 MB, no account)
    python code/film_sun.py run        writes results/film_sun.json

Why it matters: an old change of the ground that shows only at low sun would look like a new patch in December (sun 20 to 22 degrees), but not in a picture taken
at the sun height of October (30 to 31 degrees). The catalogue gives no time for the film. The sun lights the slopes that face it. So the brightness of the
mountains, compared with the direction of their slopes, gives the direction of the sun, and the direction gives the time and the height of the sun on that day.
Landsat pictures, where the direction is known, show how well this works."""
import concurrent.futures as cf
import datetime as dt
import hashlib
import json
import sys
import urllib.request

import numpy as np
from scipy import ndimage as ndi

import kh9
import mss

DEM = mss.ROOT / "data/external/dem"
TILES = ["N40_00_E088", "N40_00_E089", "N41_00_E088", "N41_00_E089"]
PX = 60.0
BOX = (mss.C[0] - 145200, mss.C[1] - 6000, mss.C[0] + 16800, mss.C[1] + 57000)
LANDSAT = ["19761010", "19761027", "19761028", "19761202", "19761221", "19770302", "19770407", "19770531", "19740520", "19730630", "19730910"]


def fetch():
    DEM.mkdir(parents=True, exist_ok=True)

    def one(t):
        f = DEM / f"Copernicus_DSM_COG_10_{t}_00_DEM.tif"
        if f.exists():
            return None
        u = f"https://copernicus-dem-30m.s3.amazonaws.com/{f.stem}/{f.name}"
        raw = urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"}), timeout=100).read()
        f.write_bytes(raw)
        return "\t".join([dt.datetime.now(dt.UTC).strftime("%Y-%m-%dT%H:%M:%SZ"), f"dem/{f.name}", str(len(raw)), hashlib.sha256(raw).hexdigest(), u])
    with cf.ThreadPoolExecutor(4) as ex:
        new = [r for r in ex.map(one, TILES) if r]
    if new:
        with open(mss.ROOT / "data/manifest/downloads.tsv", "a") as f:
            f.write("\n".join(new) + "\n")
    print(len(new), "tiles fetched")


def heights():
    import rasterio
    from rasterio.transform import from_origin
    from rasterio.warp import Resampling, reproject
    w, s, e, n = BOX
    out = np.full((int((n - s) / PX), int((e - w) / PX)), np.nan, np.float32)
    for t in TILES:
        with rasterio.open(DEM / f"Copernicus_DSM_COG_10_{t}_00_DEM.tif") as d:
            a = np.full(out.shape, np.nan, np.float32)
            reproject(rasterio.band(d, 1), a, dst_transform=from_origin(w, n, PX, PX), dst_crs="EPSG:32645", resampling=Resampling.average, dst_nodata=np.nan)
        out = np.where(np.isfinite(out), out, a)
    return out


def high(a, km=1.5):
    """Detail finer than km, points without a value left out."""
    ok = np.isfinite(a)
    k = int(round(km * 1000 / PX)) | 1
    share = ndi.uniform_filter(ok.astype(np.float32), k)
    mean = ndi.uniform_filter(np.where(ok, a, 0).astype(np.float32), k) / np.maximum(share, 1e-3)
    return np.where(ok & (share > 0.6), a - mean, np.nan), mean


def normals(z):
    gy, gx = np.gradient(z, PX)
    gy = -gy                                                     # rows run to the south
    n = np.sqrt(1 + gx ** 2 + gy ** 2)
    slope = np.degrees(np.arccos(1 / n))
    steep = (ndi.uniform_filter(np.where(np.isfinite(slope), slope, 0), 25) > 4) & (slope < 45)
    return (-gx / n, -gy / n, 1 / n), steep


def film_on_ground(im, cam, z, x, y, level, dx=0.0, dy=0.0):
    """The film at the ground points, with the shift that heights above the plain get in a slanting view."""
    even = ndi.uniform_filter(im, 5)
    x0, x1, y0, y1 = kh9.edges(im)
    t = cam.terms(x, y)
    X, Y = x + np.tensordot(cam.cor[0], t, 1) + dx, y + np.tensordot(cam.cor[1], t, 1) + dy
    al = (X - cam.mid[0]) * cam.along[0] + (Y - cam.mid[1]) * cam.along[1]
    ac = (X - cam.mid[0]) * cam.across[0] + (Y - cam.mid[1]) * cam.across[1]
    al = al + (z - level) * np.tan(np.arctan(al / kh9.HEIGHT))
    th = np.arctan(al / kh9.HEIGHT)
    c, r = (th / cam.angle + 1) / 2 * (cam.w - 1), (ac / cam.width * np.cos(th) + 1) / 2 * (cam.h - 1)
    g = ndi.map_coordinates(even, [r, c], order=1, cval=np.nan)
    return np.where((c >= x0) & (c <= x1) & (r >= y0) & (r <= y1), g, np.nan)


def fit(d, N, q):
    """Brightness as a linear function of the slope of the ground: share explained and direction of the light."""
    v = d[q]
    if len(v) < 1200:
        return None
    M = np.stack([n[q] for n in N], 1)
    k = np.abs(v) < 5 * 1.4826 * np.median(np.abs(v))
    M, v = M[k] - M[k].mean(0), v[k] - v[k].mean()
    c = np.linalg.lstsq(M, v, rcond=None)[0]
    return 1 - ((v - M @ c) ** 2).sum() / (v ** 2).sum(), np.degrees(np.arctan2(c[0], c[1])) % 360


def blocks_of(d, N, steep, reach):
    """Best shift and direction for every block of 4.8 km with enough steep ground."""
    n, (R, C) = 80, reach
    out = []
    for i in range(R, d.shape[0] - n - R + 1, n // 2):
        for j in range(C, d.shape[1] - n - C + 1, n // 2):
            s = (slice(i, i + n), slice(j, j + n))
            m = steep[s] & np.all([np.isfinite(v[s]) for v in N], 0)
            if m.mean() < 0.4 or np.isfinite(d[s]).mean() < 0.8:
                continue
            P = [v[s] for v in N]

            def at(a, b):
                e = d[i + a:i + a + n, j + b:j + b + n]
                return fit(e, P, m & np.isfinite(e))
            if R == C == 0:
                w = at(0, 0)
                if w:
                    out.append((i, j, 0, 0, w[0], w[1], 0.0))
                continue
            coarse = [(w[0], a, b) for a in range(-R + 2, R - 1, 2) for b in range(-C + 2, C - 1, 2) if (w := at(a, b))]
            if not coarse:
                continue
            _, a0, b0 = max(coarse)
            f = max((w[0], a, b, w[1]) for a in range(a0 - 1, a0 + 2) for b in range(b0 - 1, b0 + 2) if (w := at(a, b)))
            out.append((i, j, f[1], f[2], f[0], f[3], float(np.median([c[0] for c in coarse]))))
    return np.array(out)


def middle_direction(az, weight):
    v = np.average(np.stack([np.sin(np.radians(az)), np.cos(np.radians(az))], 1), axis=0, weights=weight)
    return float(np.degrees(np.arctan2(*v)) % 360)


def spread(az, weight, i, j):
    """Error of the mean direction from resampling ground cells of 9.6 km, because neighbouring blocks overlap."""
    cell = (i // 160).astype(int) * 100 + (j // 160).astype(int)
    u, rng = np.unique(cell), np.random.default_rng(1976)
    some = []
    for _ in range(400):
        k = np.concatenate([np.flatnonzero(cell == c) for c in rng.choice(u, len(u))])
        some.append(middle_direction(az[k], weight[k]))
    m = middle_direction(az, weight)
    return float(np.sqrt(np.mean([((s - m + 180) % 360 - 180) ** 2 for s in some])))


def sun(day, hour_utc, lat=41.0, lon=88.3):
    """Height and direction of the sun, good to about 0.1 degree."""
    t = dt.datetime.fromisoformat(day) + dt.timedelta(hours=hour_utc)
    n = (t - dt.datetime(2000, 1, 1, 12)).total_seconds() / 86400
    L, g = np.radians((280.460 + 0.9856474 * n) % 360), np.radians((357.528 + 0.9856003 * n) % 360)
    lam, eps = L + np.radians(1.915 * np.sin(g) + 0.020 * np.sin(2 * g)), np.radians(23.439 - 4e-7 * n)
    ra, dec = np.arctan2(np.cos(eps) * np.sin(lam), np.cos(lam)), np.arcsin(np.sin(eps) * np.sin(lam))
    H = np.radians((18.697374558 + 24.06570982441908 * n) % 24 * 15 + lon) - ra
    f = np.radians(lat)
    h = np.arcsin(np.sin(f) * np.sin(dec) + np.cos(f) * np.cos(dec) * np.cos(H))
    a = np.arctan2(-np.sin(H), np.tan(dec) * np.cos(f) - np.sin(f) * np.cos(H))
    return float(np.degrees(h)), float(np.degrees(a) % 360)


def at_direction(day, az):
    hours = np.arange(1.0, 11.0, 1 / 60)
    v = np.array([sun(day, h) for h in hours])
    i = int(np.argmin(np.abs((v[:, 1] - az + 180) % 360 - 180)))
    return float(hours[i]), float(v[i, 0])


def run():
    z = heights()
    N, steep = normals(z)
    N = [high(v)[0] for v in N]
    x, y = mss.axes(z.shape, BOX)
    if x.ndim == 1:
        x, y = np.meshgrid(x, y)
    plain = float(z[np.unravel_index(np.argmin(np.hypot(x - mss.C[0], y - mss.C[1])), x.shape)])
    im = kh9.picture("D3C1212-400951F009")
    cam = kh9.camera("D3C1212-400951F009", im)

    def detail(a):
        d, mean = high(a)
        return d / mean
    # first with a wide reach, then once more after the shift found has been taken out as a smooth function of the place
    d = detail(film_on_ground(im, cam, z, x, y, plain))
    b = blocks_of(d, N, steep, (16, 40))
    good = (b[:, 4] > 0.2) & (b[:, 4] > 5 * b[:, 6])
    T = lambda i, j: np.stack([np.ones_like(i, float), (j + 40) / 1000, ((j + 40) / 1000) ** 2, (i + 40) / 1000], -1)
    k = good.copy()
    for _ in range(4):
        cr, cc = (np.linalg.lstsq(T(b[k, 0], b[k, 1]), b[k, q], rcond=None)[0] for q in (2, 3))
        off = np.hypot(b[:, 2] - T(b[:, 0], b[:, 1]) @ cr, b[:, 3] - T(b[:, 0], b[:, 1]) @ cc)
        k = good & (off < 3)
    print(f"blocks {len(b)}, clear {good.sum()}, on the smooth shift {k.sum()}; shift to the east {60 * b[k, 3].min():.0f} to {60 * b[k, 3].max():.0f} m")
    I, J = np.mgrid[0:z.shape[0], 0:z.shape[1]]
    t = T(I - 40.0, J - 40.0)
    d = detail(film_on_ground(im, cam, z, x, y, plain, PX * (t @ cc), -PX * (t @ cr)))
    f = blocks_of(d, N, steep, (4, 4))
    f = f[(f[:, 4] > 0.2) & (np.hypot(f[:, 2], f[:, 3]) < 3)]
    km = (x[0, 0] + PX * (f[:, 1] + 40) - mss.C[0]) / 1000
    out = dict(film_blocks=[dict(km_east_of_C=float(a), explained=float(q[4]), direction=float(q[5])) for a, q in zip(km, f)], landsat=[])
    az, err = middle_direction(f[:, 5], f[:, 4]), spread(f[:, 5], f[:, 4], f[:, 0], f[:, 1])
    where = {(int(q[0]), int(q[1])) for q in f}
    # the same blocks in Landsat, where the direction is known
    for name in LANDSAT:
        for s in [s for s in mss.scenes() if s["id"][17:25] == name]:
            g = list((mss.ROOT / "data/external/c2").glob(s["id"][:25] + "_*_B5.TIF"))
            if not g:
                continue
            q = blocks_of(detail(mss.clean(mss.read(g[0], BOX))), N, steep & np.isfinite(d), (0, 0))
            if len(q) < 8:
                continue
            q = q[q[:, 4] > 0.1]
            if len(q) < 8:
                continue
            a = middle_direction(q[:, 5], q[:, 4])
            out["landsat"].append(dict(id=s["id"], blocks=len(q), known=s["sun_azimuth"], found=a, difference=(a - s["sun_azimuth"] + 180) % 360 - 180, height=s["sun_elevation"], explained=float(np.median(q[:, 4]))))
            print(f"  {s['id'][:25]}: {len(q)} blocks, light from {a:.1f}, known {s['sun_azimuth']:.1f}, difference {out['landsat'][-1]['difference']:+.1f}, {100 * out['landsat'][-1]['explained']:.0f} % explained")
    bias = [v["difference"] for v in out["landsat"]]
    worst = max(abs(v) for v in bias) if bias else float("nan")
    total = float(np.hypot(err, worst))
    hour, h = at_direction("1976-11-20", az)
    lo, hi = (at_direction("1976-11-20", az + s * 2 * total) for s in (-1, 1))
    top = max(sun("1976-11-20", q)[0] for q in np.arange(3, 9, 0.02))
    heights_ = [v[1] for v in (lo, hi)] + ([top] if az - 2 * total < 180 < az + 2 * total else [])
    out.update(direction=az, error=err, largest_error_in_landsat=worst, error_together=total, blocks=len(f), explained=float(np.median(f[:, 4])), hour_utc=hour, sun_height=h, sun_height_range_95=[min(heights_), max(max(heights_), h)], highest_possible_on_that_day=top)
    s = next(s for s in mss.scenes() if s["id"][10:25] == "151032_19761202")
    hour_s = int(s["time"][11:13]) + int(s["time"][14:16]) / 60 + int(s["time"][17:19]) / 3600
    lon, lat = np.mean(s["corners"], 0)
    out["check_of_the_sun_formula"] = dict(formula=sun("1976-12-02", hour_s, lat, lon), file=[s["sun_elevation"], s["sun_azimuth"]])
    print(f"film: {len(f)} blocks, {100 * out['explained']:.0f} % explained, light from {az:.1f} +- {err:.1f} (largest error in Landsat {worst:.1f})")
    print(f"  that is {int(hour):02d}:{int(hour % 1 * 60):02d} UTC and a sun height of {h:.1f} degrees (95 %: {out['sun_height_range_95'][0]:.1f} to {out['sun_height_range_95'][1]:.1f}); highest possible that day {top:.1f}; check {out['check_of_the_sun_formula']}")
    for a, q in sorted(zip(km, f), key=lambda v: v[0]):
        print(f"    {a:+.0f} km: from {q[5]:.0f}, {100 * q[4]:.0f} %", end=";")
    print()
    (mss.ROOT / "results/film_sun.json").write_text(json.dumps(out, indent=1))


if __name__ == "__main__":
    dict(fetch=fetch, run=run)[sys.argv[1]]()
