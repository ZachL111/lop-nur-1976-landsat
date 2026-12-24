"""Tools shared by all tests: read a Landsat MSS file onto a fixed grid, clean it, line two pictures up, match their brightness, measure.

All maps are in UTM zone 45 N (EPSG:32645). "Window" is the 80 by 75 km window of the package, C the centre of the patch (PREDICTIONS.md)."""
import datetime as dt
import json
import pathlib

import numpy as np
from scipy import ndimage as ndi

ROOT = pathlib.Path(__file__).resolve().parent.parent
EXT, KEPT = ROOT / "data/external", ROOT / "data/derived"         # the originals (not in the repository) and the small parts of them that are
C = (732394.0, 4520991.0)
WINDOW = (683970.0, 4485990.0, 763950.0, 4560990.0)          # west, south, east, north
INNER, RING, FAR = 10.0, (14.0, 22.0), 22.0                    # km
TEST_DAY = dt.date(1976, 11, 17)


def weather(name):
    """A weather file: the original if it is there, else the part kept in the repository."""
    p = EXT / "weather" / name
    return p if p.exists() else KEPT / "weather" / name


def scenes():
    return json.loads((ROOT / "data/manifest/scenes.json").read_text())


def read(path, box=WINDOW, px=60.0):
    """The part of a file inside the box, as float with nan where there is no picture. Pictures in another UTM zone are moved to zone 45.
    Without the original, the window kept by code/keep.py is read, which holds the same points."""
    path = pathlib.Path(path)
    kept = KEPT / "window" / f"{path.stem}.png"
    if not path.exists() and kept.exists() and box == WINDOW and px == 60.0:
        from PIL import Image
        out = np.array(Image.open(kept), np.float32)
        out[out == 0] = np.nan
        return out
    import rasterio
    from rasterio.transform import from_origin
    from rasterio.warp import Resampling, reproject
    w, s, e, n = box
    shape = (int(round((n - s) / px)), int(round((e - w) / px)))
    out = np.zeros(shape, np.uint8)
    with rasterio.open(path) as f:
        reproject(f.read(1), out, src_transform=f.transform, src_crs=f.crs, src_nodata=0, dst_transform=from_origin(w, n, px, px), dst_crs="EPSG:32645", dst_nodata=0, resampling=Resampling.nearest)
    out = out.astype(np.float32)
    out[out == 0] = np.nan
    return out


def clean(a, limit=0.25, floor=12.0):
    """Take out dropped scan lines and single bad points: values that differ from the median of 5 by 5 by more than a quarter (at least 12 steps)."""
    ok = np.isfinite(a)
    f = np.where(ok, a, 0).astype(np.float32)
    med = ndi.median_filter(f, 5)
    out = a.copy()
    out[ok & (np.abs(f - med) > np.maximum(floor, limit * med))] = np.nan
    return out


def average(a, k):
    """Means of k by k points; a mean needs at least half of its points."""
    h, w = a.shape[0] // k * k, a.shape[1] // k * k
    b = a[:h, :w].reshape(h // k, k, w // k, k)
    ok = np.isfinite(b)
    n = ok.sum((1, 3))
    return np.where(n >= k * k / 2, np.where(ok, b, 0).sum((1, 3)) / np.maximum(n, 1), np.nan).astype(np.float32)


def axes(shape, box=WINDOW):
    w, s, e, n = box
    x = w + (np.arange(shape[1]) + 0.5) * (e - w) / shape[1]
    y = n - (np.arange(shape[0]) + 0.5) * (n - s) / shape[0]
    return np.meshgrid(x, y)


def distance(shape, centre=C, box=WINDOW):
    x, y = axes(shape, box)
    return np.hypot(x - centre[0], y - centre[1]) / 1000.0


def gradient(a):
    ok = np.isfinite(a)
    f = np.where(ok, a, np.nanmean(a) if ok.any() else 0)
    f = ndi.gaussian_filter(f, 1.0)
    g = np.hypot(ndi.sobel(f, 0), ndi.sobel(f, 1))
    edge = ndi.binary_erosion(ok, iterations=3)
    return np.where(edge, g, np.nan)


def offset(a, b, reach=12):
    """Whole-point shift (rows, columns) of picture a against picture b, from their gradient images, and how clearly the peak stands out."""
    ga, gb = gradient(a), gradient(b)
    both = [np.where(np.isfinite(g), np.minimum(g, np.nanpercentile(g, 99)) - np.nanmean(np.minimum(g, np.nanpercentile(g, 99))), 0) for g in (ga, gb)]
    c = np.fft.fftshift(np.fft.irfft2(np.fft.rfft2(both[0]) * np.conj(np.fft.rfft2(both[1])), s=a.shape))
    h, w = a.shape[0] // 2, a.shape[1] // 2
    win = c[h - reach:h + reach + 1, w - reach:w + reach + 1]
    i, j = np.unravel_index(np.argmax(win), win.shape)
    med = np.median(win)
    return int(i - reach), int(j - reach), float((win.max() - med) / (1.4826 * np.median(np.abs(win - med)) + 1e-9))


def move(a, rows, cols):
    """Undo a shift found by offset()."""
    out = np.full_like(a, np.nan)
    h, w = a.shape
    y0, y1, x0, x1 = max(0, -rows), min(h, h - rows), max(0, -cols), min(w, w - cols)
    out[y0:y1, x0:x1] = a[y0 + rows:y1 + rows, x0 + cols:x1 + cols]
    return out


def line(a, b, where):
    """Robust straight line a = gain * b + base on the points 'where'; six rounds, points beyond 2.5 standard deviations left out."""
    k = where & np.isfinite(a) & np.isfinite(b)
    x, y = b[k].astype(float), a[k].astype(float)
    good = np.ones(len(x), bool)
    for _ in range(6):
        gain, base = np.polyfit(x[good], y[good], 1)
        e = y - gain * x - base
        good = np.abs(e) < 2.5 * e[good].std()
        if good.sum() < 100:                # no line can be found: the picture is not usable
            return 1.0, 0.0, float("inf")
    return float(gain), float(base), float(e[good].std())


def change(a, b, r):
    """Change of picture a against picture b in steps of b, after the match on the ground more than 22 km from the centre, and the scatter of the match."""
    gain, base, scatter = line(a, b, r > FAR)
    return (a - base) / gain - b, gain, base, scatter / abs(gain)


def rings(r):
    return r < INNER, (r >= RING[0]) & (r < RING[1])


def contrast(d, b, r):
    """Main measure K: mean change inside 10 km minus mean change at 14 to 22 km, in percent of the level of picture b inside 10 km. Also the share of the inner circle seen."""
    inner, ring = rings(r)
    ok = np.isfinite(d)
    seen = float((ok & inner).sum() / inner.sum())
    if not (ok & inner).any() or not (ok & ring).any():
        return float("nan"), seen
    return float(100 * (d[ok & inner].mean() - d[ok & ring].mean()) / np.nanmean(b[inner])), seen


def fine(a, km, px):
    """Detail smaller than about 1 km."""
    ok = np.isfinite(a)
    s = km * 1000 / px
    k = ndi.gaussian_filter(ok.astype(np.float32), s)
    return np.where(ok, a - ndi.gaussian_filter(np.where(ok, a, 0), s) / np.maximum(k, 1e-3), np.nan)


def texture(a, b, where, px, km=0.96):
    """Agreement of the fine detail of two pictures on the points 'where': correlation and slope."""
    x, y = fine(b, km, px), fine(a, km, px)
    k = where & np.isfinite(x) & np.isfinite(y)
    if k.sum() < 200:
        return float("nan"), float("nan")
    x, y = x[k], y[k]
    q = (np.abs(x) < 4 * x.std()) & (np.abs(y) < 4 * y.std())
    if q.sum() < 100:
        return float("nan"), float("nan")
    return float(np.corrcoef(x[q], y[q])[0, 1]), float(np.polyfit(x[q], y[q], 1)[0])
