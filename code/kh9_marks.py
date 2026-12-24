"""Is there a burst mark that is missing on 11 September 1976 and present in summer 1977? (Addendum 4 of PREDICTIONS.md)

    python code/kh9_marks.py catalogue                 dates, corners and addresses of the frames from the public catalogue (data/manifest/kh9_frames2.json)
    python code/fetch.py kh9b                          their previews
    python code/kh9_marks.py lineup                    line all of them up with Landsat (results/kh9_lineup2.json)
    python code/kh9_marks.py pairs FOLDER KEYFILE      pairs of squares under random names for the blind look
    python code/kh9_marks.py judge                     apply the rule to its answer (results/kh9_marks.json)"""
import concurrent.futures as cf
import html
import json
import pathlib
import re
import sys
import time
import urllib.request

import numpy as np
from scipy import ndimage as ndi

import kh9
import mss

LIST = mss.ROOT / "data/manifest/kh9_frames2.json"
LINE = mss.ROOT / "results/kh9_lineup2.json"
WANTED = {"300532": "A001 A002 A003 A004 F001 F002 F003", "100148": "A001 A002 A003", "200334": "F010 F011 F012 F013", "300528": "A003 A004 A005 A006 A007 A008",
          "100094": "A009 A010 A011 A012 A013 A014", "200490": "A024 A025 A026 A027 A028", "100024": "A024 A025 A026 A027 A028 A029", "200434": "A003 A004 A005 A006 A007",
          "200676": "A004 A005 A006 A007 A008 A009", "400843": "F009 F010 F011 F012 A010 A011 A012 A013"}
MISSION = {"300532": 1212, "400843": 1212, "100148": 1213, "200334": 1213, "300528": 1213, "100094": 1214, "200490": 1214, "100024": 1215, "200434": 1215, "200676": 1215}


def names():
    return [f"D3C{MISSION[op]}-{op}{f}" for op, v in WANTED.items() for f in v.split()]


def entry(name):
    for i in range(4):
        try:
            t = urllib.request.urlopen(urllib.request.Request(f"https://earthexplorer.usgs.gov/scene/metadata/full/5e7c41f3ffaaf662/{name}/", headers={"User-Agent": "Mozilla/5.0"}), timeout=60).read().decode("utf8", "replace")
            break
        except Exception:
            if i == 3:
                raise
            time.sleep(2)
    plain = lambda s: html.unescape(re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", s))).strip()
    d = {plain(a): plain(b) for a, b in re.findall(r"(?s)<tr[^>]*>\s*<t[dh][^>]*>(.*?)</t[dh]>\s*<t[dh][^>]*>(.*?)</t[dh]>", t)}
    d["browse"] = re.search(r'https://ims\.cr\.usgs\.gov/browse/declass3/[^"&]+\.jpg', t).group(0)
    return name, d


def catalogue():
    with cf.ThreadPoolExecutor(6) as pool:
        out = dict(pool.map(entry, names()))
    LIST.write_text(json.dumps(out, indent=1))
    print(len(out), "frames of", sorted({d["Acquisition Date"] for d in out.values()}))


def rough(im, d, ref, stretches=(-0.12, -0.08, -0.04, 0.0, 0.04, 0.08)):
    """Start values: shift and stretch with the best match of the whole overlap, found with one Fourier transform for each stretch."""
    x, y = mss.axes(ref.shape, kh9.BOX)
    B, OB = kh9.level(ref)
    best = None
    pad = (B.shape[0] * 2, B.shape[1] * 2)
    fb, fo = np.conj(np.fft.rfft2(B, pad)), np.conj(np.fft.rfft2(OB.astype(float), pad))
    for st in stretches:
        cam = kh9.Camera(d, im.shape)
        cam.cor[0, 1] = st * 40000
        A, OA = kh9.level(kh9.on_ground(im, cam, x, y))
        if OA.mean() < 0.02:
            continue
        c, n = np.fft.irfft2(np.fft.rfft2(A, pad) * fb, pad), np.fft.irfft2(np.fft.rfft2(OA.astype(float), pad) * fo, pad)
        c = np.where(n > 0.5 * OA.sum(), c / np.sqrt(np.maximum(n, 1)), 0)
        i, j = np.unravel_index(np.argmax(c), c.shape)
        s = 1.4826 * np.median(np.abs(c[c != 0]))
        i, j = i - pad[0] if i > pad[0] // 2 else i, j - pad[1] if j > pad[1] // 2 else j
        # picture content at x belongs to x - j; the correction is added to the ground point before it is looked up on the film
        if best is None or c.max() / s > best[0]:
            best = (float(c.max() / s), st, float(j * kh9.PX), float(-i * kh9.PX))
    return best


def one(name):
    d = json.loads(LIST.read_text())[name]
    ref = kh9.landsat()
    im = kh9.picture(name)
    x, y = mss.axes(ref.shape, kh9.BOX)
    B, OB = kh9.level(ref)
    r = np.hypot(x - mss.C[0], y - mss.C[1]) / 1000
    best = rough(im, d, ref)
    rec = dict(date=d["Acquisition Date"], start=best, lined_up=False)
    tries = [best] if best else []
    for _, st, dx, dy in tries:
        cam = kh9.Camera(d, im.shape)
        cam.cor[0, 0], cam.cor[1, 0], cam.cor[0, 1] = dx, dy, st * 40000
        for size, reach, degree, tol in kh9.STEPS:
            m = kh9.tiles(kh9.on_ground(im, cam, x, y), B, OB, size, reach)
            good = m[(m[:, 4] > 0.25) & (m[:, 4] > 1.25 * m[:, 5])]
            if len(good) < 8:
                break
            cam.cor, ok, e = kh9.fit(cam, good, degree, tol)
        if len(good) >= 8:
            rms = float(np.sqrt((e[ok] ** 2).mean()))
            rec.update(tiles=len(m), clear=len(good), on_the_fit=int(ok.sum()), rms_m=rms, match=float(np.median(good[ok][:, 4])), correction=cam.cor.tolist(), lined_up=bool(rms < 500 and ok.sum() >= 15 and ok.mean() > 0.5))
            g = kh9.on_ground(im, cam, x, y)
            rec["inner_circle_seen"] = float(np.isfinite(g[r < 10]).mean())
            q = np.isfinite(g)
            rec["seen_km"] = [float(v) for v in ((x[q].min() - mss.C[0]) / 1000, (x[q].max() - mss.C[0]) / 1000, (y[q].min() - mss.C[1]) / 1000, (y[q].max() - mss.C[1]) / 1000)] if q.any() else None
        else:
            rec.update(tiles=len(m), clear=len(good))
    return name, rec


def lineup():
    """Two frames at a time (0.9 GB each); every result is written at once, and frames that are done already are skipped."""
    out = json.loads(LINE.read_text()) if LINE.exists() else {}
    todo = [n for n in json.loads(LIST.read_text()) if n not in out]
    with cf.ProcessPoolExecutor(2) as pool:
        for n, v in pool.map(one, todo):
            out[n] = v
            LINE.write_text(json.dumps(out, indent=1))
            print(n, "lined up" if v["lined_up"] else "NOT lined up", flush=True)
    out = {n: out[n] for n in json.loads(LIST.read_text())}
    LINE.write_text(json.dumps(out, indent=1))
    for n, v in out.items():
        print(n, v["date"], "lined up" if v["lined_up"] else "NOT lined up", "start %.1f %s" % (v["start"][0], [round(z, 2) for z in v["start"][1:]]) if v["start"] else "", {k: (round(v[k], 2) if isinstance(v[k], float) else v[k]) for k in ("tiles", "clear", "on_the_fit", "rms_m", "match", "inner_circle_seen") if k in v}, [round(z) for z in v.get("seen_km") or []])


if __name__ == "__main__":
    {"catalogue": catalogue, "lineup": lineup}[sys.argv[1]](*sys.argv[2:])
