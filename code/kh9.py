"""KH-9 previews of the US Geological Survey (Addendum 2 of PREDICTIONS.md).

    python code/kh9.py lineup                 line every preview up with the Landsat picture of 27 October 1976 (results/kh9_lineup.json)
    python code/kh9.py crops FOLDER KEYFILE   strips under random names for the blind look, the key goes to KEYFILE
    python code/kh9.py judge                  apply the rule of Addendum 2 to the answer of the blind look (results/kh9_blind.json)

A KH-9 frame is one sweep of a panoramic camera: along the film equal steps are equal angles, so the ground scale grows towards both ends.
The map from ground to film is this camera model with the catalogue corners, corrected by a smooth function of second degree, which is fitted
to the shifts of several hundred small tiles against Landsat."""
import json
import pathlib
import sys

import numpy as np
from PIL import Image
from scipy import ndimage as ndi

import mss

Image.MAX_IMAGE_PIXELS = None
OUT = mss.ROOT / "results/kh9_lineup.json"
MARGIN, PX, HEIGHT = 12000.0, 120.0, 170000.0          # search box beyond the window (m), grid (m), height of the camera (m, only a start value: the correction takes up the rest)
BOX = (mss.WINDOW[0] - MARGIN, mss.WINDOW[1] - MARGIN, mss.WINDOW[2] + MARGIN, mss.WINDOW[3] + MARGIN)
START = {"D3C1212-100161A012": (0, 0, 0), "D3C1212-100161F011": (-12, -5, -0.08), "D3C1212-300532A001": (14.0, -1.8, 0),
         "D3C1212-300532A002": (6, -5, -0.08), "D3C1212-400951F009": (-2.9, -0.8, 0)}      # km east, km north, stretch; found by trying a net of starts
STEPS = ((96, 60, 1, 1500), (64, 40, 1, 900), (64, 25, 2, 500), (48, 12, 2, 300), (48, 10, 2, 240), (48, 8, 2, 240))      # tile, reach (points), degree, tolerance (m)


def frames():
    return json.loads((mss.ROOT / "data/manifest/kh9_frames.json").read_text())


def picture(name):
    return np.asarray(Image.open(mss.ROOT / f"data/external/kh9/{name}.jpg")).astype(np.float32)


def landsat(box=BOX, k=2):
    """27 October 1976, band 5: rows 32 and 31 of the same pass joined."""
    a, b = (mss.average(mss.clean(mss.read(mss.ROOT / f"data/external/c2/LM02_L1TP_15103{r}_19761027_20200907_02_T2_B5.TIF", box)), k) for r in (2, 1))
    return np.where(np.isfinite(a), a, b)


def level(z, s=6):
    """Detail smaller than about 1.4 km in units of its own strength, and where it is known."""
    ok = np.isfinite(z)
    k = ndi.gaussian_filter(ok.astype(float), s)
    low = ndi.gaussian_filter(np.where(ok, z, 0), s) / np.maximum(k, 1e-3)
    g = ok & (k > 0.6)
    d = np.where(g, z - low, 0)
    sd = np.sqrt(ndi.gaussian_filter(d * d, 2 * s) / np.maximum(ndi.gaussian_filter(g.astype(float), 2 * s), 1e-3))
    return np.where(g, np.clip(d / np.maximum(sd, 1e-6), -4, 4), 0), g


class Camera:
    def __init__(self, d, shape, correction=None):
        from pyproj import Transformer
        to = Transformer.from_crs(4326, 32645, always_xy=True)
        nw, ne, se, sw = (np.array(to.transform(float(d[k + " Corner Long dec"]), float(d[k + " Corner Lat dec"]))) for k in ("NW", "NE", "SE", "SW"))
        west, east = (nw + sw) / 2, (ne + se) / 2
        self.mid, ax = (west + east) / 2, east - west
        half = np.hypot(*ax) / 2
        self.along = ax / (2 * half)
        self.across = np.array([self.along[1], -self.along[0]])           # to the south
        self.angle = np.arctan(half / HEIGHT)
        self.width = (np.hypot(*(nw - sw)) + np.hypot(*(ne - se))) / 4 * np.cos(self.angle)
        self.h, self.w = shape
        self.cor = np.zeros((2, 6)) if correction is None else np.array(correction)

    @staticmethod
    def terms(x, y):
        u, v = (x - mss.C[0]) / 40000, (y - mss.C[1]) / 40000
        return np.stack([np.ones_like(u), u, v, u * u, u * v, v * v])

    def pixel(self, x, y):
        """Column and row of a point on the ground."""
        t = self.terms(x, y)
        x, y = x + np.tensordot(self.cor[0], t, 1), y + np.tensordot(self.cor[1], t, 1)
        al = (x - self.mid[0]) * self.along[0] + (y - self.mid[1]) * self.along[1]
        ac = (x - self.mid[0]) * self.across[0] + (y - self.mid[1]) * self.across[1]
        th = np.arctan(al / HEIGHT)
        return (th / self.angle + 1) / 2 * (self.w - 1), (ac / self.width * np.cos(th) + 1) / 2 * (self.h - 1)


def edges(im):
    """The part of the scan that is picture: first and last column and row, a few points inside the black border with its printed label."""
    cols = np.median(im[300:1600], 0)
    c = np.where(cols > 0.4 * np.median(cols))[0]
    rows = np.median(im[:, c.min() + 300:c.max() - 300], 1)
    r = np.where(rows > 0.6 * np.median(rows[300:1600]))[0]
    r = r[(r > 0) & (r < im.shape[0] - 1)]
    return int(c.min()) + 6, int(c.max()) - 6, int(r.min()) + 6, int(r.max()) - 4


KEPT = {}                       # smoothed frames and edges, so that they are worked out only once


def on_ground(im, cam, x, y, smooth=9):
    if (id(im), smooth) not in KEPT:
        KEPT[id(im), smooth] = (im, ndi.uniform_filter(im, smooth), edges(im))
    _, even, (x0, x1, y0, y1) = KEPT[id(im), smooth]
    c, r = cam.pixel(x, y)
    g = ndi.map_coordinates(even, [r, c], order=1, cval=np.nan)
    return np.where((c >= x0) & (c <= x1) & (r >= y0) & (r <= y1), g, np.nan)


def tiles(g, B, OB, size, reach):
    """Shift of each tile of the preview against Landsat, with the height of the best and of the next best match."""
    A, OA = level(g)
    out = []
    for i in range(0, A.shape[0] - size + 1, size // 2):
        for j in range(0, A.shape[1] - size + 1, size // 2):
            m = OA[i:i + size, j:j + size]
            if m.mean() < 0.45:
                continue
            a = A[i:i + size, j:j + size] * m
            i0, i1, j0, j1 = max(0, i - reach), min(B.shape[0], i + size + reach), max(0, j - reach), min(B.shape[1], j + size + reach)
            b, o = B[i0:i1, j0:j1], OB[i0:i1, j0:j1].astype(float)
            sh = (b.shape[0] + size, b.shape[1] + size)
            F, G = np.conj(np.fft.rfft2(a, sh)), np.conj(np.fft.rfft2(m.astype(float), sh))
            hh, ww = b.shape[0] - size + 1, b.shape[1] - size + 1
            c, n, q = (np.fft.irfft2(np.fft.rfft2(z, sh) * K, sh)[:hh, :ww] for z, K in ((b, F), (o, G), (b * b, G)))
            cc = np.where(n > 0.7 * m.sum(), c / np.sqrt(np.maximum(q, 1) * max((a * a).sum(), 1e-9)), 0)
            k, l = np.unravel_index(np.argmax(cc), cc.shape)
            v, rest = cc[k, l], cc.copy()
            rest[max(0, k - 5):k + 6, max(0, l - 5):l + 6] = -1

            def part(p, q0, r):
                return 0.0 if 2 * q0 - p - r <= 0 else (r - p) / (2 * (2 * q0 - p - r))
            dk = part(cc[k - 1, l], v, cc[k + 1, l]) if 0 < k < hh - 1 else 0.0
            dl = part(cc[k, l - 1], v, cc[k, l + 1]) if 0 < l < ww - 1 else 0.0
            out.append((BOX[0] + (j + size / 2) * PX, BOX[3] - (i + size / 2) * PX, (j0 + l + dl - j) * PX, -(i0 + k + dk - i) * PX, v, rest.max()))
    return np.array(out).reshape(-1, 6)


def fit(cam, m, degree, tol):
    t0 = cam.terms(m[:, 0], m[:, 1])
    x1, y1 = m[:, 0] + np.tensordot(cam.cor[0], t0, 1), m[:, 1] + np.tensordot(cam.cor[1], t0, 1)
    qx, qy = m[:, 0] + m[:, 2], m[:, 1] + m[:, 3]
    nb = {1: 3, 2: 6}[degree]
    A, t = cam.terms(qx, qy)[:nb].T, np.stack([x1 - qx, y1 - qy], 1)
    rng, best = np.random.default_rng(1), np.zeros(len(m), bool)
    for _ in range(400):
        k = rng.choice(len(m), nb, replace=False)
        try:
            s = np.linalg.solve(A[k], t[k])
        except np.linalg.LinAlgError:
            continue
        good = np.hypot(*(A @ s - t).T) < tol
        if good.sum() > best.sum():
            best = good
    for _ in range(2):
        s = np.linalg.lstsq(A[best], t[best], rcond=None)[0]
        e = np.hypot(*(A @ s - t).T)
        best = e < tol
    cor = np.zeros((2, 6))
    cor[:, :nb] = s.T
    return cor, best, e


def lineup():
    ref = landsat()
    B, OB = level(ref)
    x, y = mss.axes(ref.shape, BOX)
    r = np.hypot(x - mss.C[0], y - mss.C[1]) / 1000
    out = {}
    for name, d in frames().items():
        im = picture(name)
        cam = Camera(d, im.shape)
        rec = dict(date=d["Acquisition Date"], edges=edges(im))
        if name in START:
            cam.cor[0, 0], cam.cor[1, 0], cam.cor[0, 1] = START[name][0] * 1000, START[name][1] * 1000, START[name][2] * 40000
            for size, reach, degree, tol in STEPS:
                m = tiles(on_ground(im, cam, x, y), B, OB, size, reach)
                good = m[(m[:, 4] > 0.25) & (m[:, 4] > 1.25 * m[:, 5])]
                cam.cor, ok, e = fit(cam, good, degree, tol)
            near = ok & (np.hypot(good[:, 0] - mss.C[0], good[:, 1] - mss.C[1]) < 25000)
            g = on_ground(im, cam, x, y)
            rec.update(lined_up=bool(np.sqrt((e[near] ** 2).mean()) < 500), tiles=len(m), clear=len(good), on_the_fit=int(ok.sum()), rms_m=float(np.sqrt((e[ok] ** 2).mean())), rms_near_m=float(np.sqrt((e[near] ** 2).mean())),
                       match=float(np.median(good[ok][:, 4])), inner_circle_seen=float(np.isfinite(g[r < 10]).mean()), correction=cam.cor.tolist())
        else:
            m = tiles(on_ground(im, cam, x, y), B, OB, 96, 60)
            rec.update(lined_up=False, tiles=len(m), clear=int(((m[:, 4] > 0.25) & (m[:, 4] > 1.25 * m[:, 5])).sum()), best_match=float(m[:, 4].max()))
        c = cam.pixel(np.array(mss.C[0]), np.array(mss.C[1]))
        step = cam.pixel(np.array(mss.C[0] + 1000 * cam.along[0]), np.array(mss.C[1] + 1000 * cam.along[1])), cam.pixel(np.array(mss.C[0] + 1000 * cam.across[0]), np.array(mss.C[1] + 1000 * cam.across[1]))
        rec.update(centre_column_row=[float(c[0]), float(c[1])], metres_per_point=[1000 / float(np.hypot(step[0][0] - c[0], step[0][1] - c[1])), 1000 / float(np.hypot(step[1][0] - c[0], step[1][1] - c[1]))])
        out[name] = rec
        print(name, {k: (round(v, 3) if isinstance(v, float) else v) for k, v in rec.items() if k != "correction"})
    OUT.write_text(json.dumps(out, indent=1))


def camera(name, im):
    rec = json.loads(OUT.read_text())[name]
    return Camera(frames()[name], im.shape, rec.get("correction"))


def size(name):
    """Height and width of a frame in points; kept in data/derived/kh9_sizes.json for those who do not have the previews."""
    f, kept = mss.EXT / f"kh9/{name}.jpg", mss.KEPT / "kh9_sizes.json"
    known = json.loads(kept.read_text()) if kept.exists() else {}
    if f.exists() and name not in known:
        w, h = Image.open(f).size
        known[name] = [h, w]
        kept.write_text(json.dumps(known, indent=1, sort_keys=True))
    return tuple(known[name])


def crops(folder, keyfile):
    """Strips of about 80 km: one of each frame with C somewhere off the middle, and others of the frames of September and November that end at least 15 km from C."""
    import secrets
    folder = pathlib.Path(folder)
    folder.mkdir(parents=True, exist_ok=True)
    assert not list(folder.iterdir()), "folder not empty"
    seed = secrets.randbits(64)
    rng = np.random.default_rng(seed)
    wanted = [(n, None) for n in frames()]
    wanted += [("D3C1212-400951F009", d) for d in (-175, -95, 15)] + [("D3C1212-300532A001", -80), ("D3C1212-300532A002", -100), ("D3C1212-300655A002", 95), ("D3C1212-300655A002", 230)]      # start of the strip in km from C along the film
    order, key = rng.permutation(len(wanted)), {}
    for k, w in enumerate(order):
        name, start = wanted[w]
        im = picture(name)
        cam = camera(name, im)
        x0, x1, y0, y1 = edges(im)
        y0 = max(y0, 110)                       # the scan of some frames carries a printed date at the top edge

        def column(km):
            return float(cam.pixel(np.array(mss.C[0] + km * 1000 * cam.along[0]), np.array(mss.C[1] + km * 1000 * cam.along[1]))[0])
        if start is None:
            f = rng.uniform(0.2, 0.42) if rng.random() < 0.5 else rng.uniform(0.58, 0.8)
            a = -80 * f
        else:
            a = start
        end = a + 80 if start is None else (min(a + 80, -15) if a < 0 else a + 80)
        if column(end) > x1 and start is None:                 # C lies near the end of the film: the strip ends there
            while column(end) > x1:
                end -= 0.5
            a = end - 80
        ca, cb = int(max(x0, column(a))), int(min(x1, column(end)))
        part = im[y0:y1 + 1, ca:cb + 1]
        lo, hi = np.percentile(part, [0.3, 99.7])
        q = f"q{k + 1:02d}"
        Image.fromarray(np.uint8(np.clip((part - lo) / (hi - lo), 0, 1) * 255)).save(folder / f"{q}.png")
        s = mss.average(part, 5)
        lo, hi = np.percentile(s, [0.5, 99.5])
        Image.fromarray(np.uint8(np.clip((s - lo) / (hi - lo), 0, 1) * 255)).save(folder / f"{q}_small.png")
        key[q] = dict(frame=name, holds_C=start is None, first_column=ca, first_row=y0, size=[part.shape[1], part.shape[0]])
    pathlib.Path(keyfile).write_text(json.dumps(dict(seed=seed, strips=key), indent=1))
    print(len(key), "strips written")


def ground(cam, column, row):
    """The point on the ground that belongs to a point of the film."""
    x, y = mss.C
    for _ in range(30):
        c0 = np.array(cam.pixel(np.array(x), np.array(y)))
        cx, cy = np.array(cam.pixel(np.array(x + 100.0), np.array(y))), np.array(cam.pixel(np.array(x), np.array(y + 100.0)))
        step = np.linalg.solve(np.stack([(cx - c0) / 100, (cy - c0) / 100], 1), np.array([column, row]) - c0)
        step *= min(1, 20000 / max(np.hypot(*step), 1e-9))
        x, y = x + step[0], y + step[1]
    return float(x), float(y)


def judge():
    """A mark counts if rays, rings or an inner spot show its centre and the session is at least 50 % sure of it."""
    import hashlib
    raw = (mss.ROOT / "review/kh9_key.json").read_text()
    # the first key was lost in a restart; the recovered one was published before the answer was read (DECISIONS.md, point 13; tools/check_strips.py)
    known = [(mss.ROOT / "review" / f).read_text().strip() for f in ("kh9_key.sha256", "kh9_key_recovered.sha256")]
    assert hashlib.sha256(raw.encode()).hexdigest() in known, "the key is not one of the two that were fixed before"
    key, answer = json.loads(raw)["strips"], json.loads((mss.ROOT / "review/kh9_answer.json").read_text())
    marks = []
    for m in answer["marks"]:
        k = key[m["picture"]]
        cam = Camera(frames()[k["frame"]], size(k["frame"]), json.loads(OUT.read_text())[k["frame"]].get("correction"))
        x, y = ground(cam, k["first_column"] + m["column"], k["first_row"] + m["row"])
        by = [b for b in m["centre_shown_by"] if b in ("rays", "rings", "inner spot")]
        marks.append(dict(m, frame=k["frame"], date=frames()[k["frame"]]["Acquisition Date"], holds_C=k["holds_C"], east=x, north=y, km_from_C=float(np.hypot(x - mss.C[0], y - mss.C[1]) / 1000), counts=bool(by) and m["certainty_percent"] >= 50))
    counted = [m for m in marks if m["counts"]]
    here = [m for m in counted if m["holds_C"] and m["date"] == "1976/11/20"]
    older = [m for m in counted if m["holds_C"] and m["date"] != "1976/11/20"]
    others = sorted({m["picture"] for m in counted if not (m["holds_C"] and m["date"] == "1976/11/20")})
    new = [m for m in here if not any(np.hypot(m["east"] - o["east"], m["north"] - o["north"]) < 2000 for o in older)]
    new.sort(key=lambda m: -m["certainty_percent"])
    if not new or len(others) > 1:
        res, point = "NO DATA", None
    else:
        point = new[0]
        res = "PASS" if point["km_from_C"] <= 8 else ("FAIL" if point["km_from_C"] > 12 else "UNCLEAR")
    (mss.ROOT / "results/kh9_blind.json").write_text(json.dumps(dict(marks=marks, new_marks_on_20_november=new, other_strips_with_marks=others, point=point, result_for_test7=res), indent=1))
    for m in marks:
        print(m["picture"], m["date"], "holds C" if m["holds_C"] else "", m["centre_shown_by"], f"{m['certainty_percent']} %, {m['diameter_km']} km wide, {m['km_from_C']:.1f} km from C ({m['east']:.0f} E, {m['north']:.0f} N)")
    print("new on 20 November:", len(new), "; other strips with marks:", others, "; result for Test 7:", res)


if __name__ == "__main__":
    {"lineup": lineup, "crops": crops, "judge": judge}[sys.argv[1]](*sys.argv[2:])
