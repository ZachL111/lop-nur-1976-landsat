"""Is there a burst mark that is missing on 11 September 1976 and present in summer 1977? (Addendum 4 of PREDICTIONS.md)

    python code/kh9_marks.py catalogue                 dates, corners and addresses of the frames from the public catalogue (data/manifest/kh9_frames2.json)
    python code/fetch.py kh9b                          their previews
    python code/kh9_marks.py lineup                    line all of them up with Landsat (results/kh9_lineup2.json)
    python code/kh9_marks.py november                  measure 8c: does a frame of 6 November 1976 reach the inner circle? (results/kh9_november.json)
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


def eastern_end(name):
    """The eastern end of the film between 12 km north and 12 km south of C, in km east of C, and the share of the inner circle on the film."""
    rec, d = json.loads(LINE.read_text())[name], json.loads(LIST.read_text())[name]
    im = kh9.picture(name)
    cam = kh9.Camera(d, im.shape)
    if rec["lined_up"]:
        cam.cor = np.array(rec["correction"])
    else:                                       # only the start values: shift and stretch, good to about a kilometre
        _, st, dx, dy = rec["start"]
        cam.cor[0, 0], cam.cor[1, 0], cam.cor[0, 1] = dx, dy, st * 40000
    x0, x1, y0, y1 = kh9.edges(im)
    x, y = np.meshgrid(np.arange(-60, 40, 0.1), np.arange(-60, 60, 0.5))
    c, r = cam.pixel(mss.C[0] + x * 1000, mss.C[1] + y * 1000)
    on = (c >= x0) & (c <= x1) & (r >= y0) & (r <= y1)
    return float(x[on].max()), float(on[np.hypot(x, y) < 10].mean())


def november():
    out = {}
    for n in [n for n in json.loads(LIST.read_text()) if "400843" in n]:
        rec = json.loads(LINE.read_text())[n]
        end, share = eastern_end(n)
        out[n] = dict(lined_up=rec["lined_up"], match_of_the_start=rec["start"][0], eastern_end_km_from_C=end, inner_circle_seen=share)
        print(n, out[n])
    best = max(v["inner_circle_seen"] for v in out.values())
    res = dict(rule="Addendum 4, measure 8c: needs a frame with at least 15 % of the inner circle", frames=out, largest_share=best, result="measure it" if best >= 0.15 else "NO DATA")
    (mss.ROOT / "results/kh9_november.json").write_text(json.dumps(res, indent=1))
    print(res["result"], best)


# date A, date B, kind; 26 August 1977 (operation 334) is left out because its frames could not be lined up (DECISIONS.md, point 14)
PAIRS = [("300532", "100148", "target"), ("300532", "300528", "target"),
         ("100094", "200490", "same place"), ("100024", "200434", "same place"), ("200434", "200676", "same place"),
         ("300532", "100148", "west"), ("300532", "300528", "west"), ("200490", "200434", "west")]
SIDE, STEP = 40000.0, 16.0


def square(op, cx, cy):
    """One date on a square of 40 by 40 km at 16 m: all its frames that line up, matched to Landsat by a trend of first degree, blended where they overlap."""
    line, lst = json.loads(LINE.read_text()), json.loads(LIST.read_text())
    n = int(SIDE / STEP)
    x, y = np.meshgrid(cx + (np.arange(n) + 0.5) * STEP - SIDE / 2, cy - (np.arange(n) + 0.5) * STEP + SIDE / 2)
    ref = kh9.landsat()
    gx, gy = mss.axes(ref.shape, kh9.BOX)
    total, weight = np.zeros((n, n), np.float32), np.zeros((n, n), np.float32)
    used = []
    for name in [k for k in lst if f"-{op}" in k and line[k]["lined_up"]]:
        im = kh9.picture(name)
        cam = kh9.Camera(lst[name], im.shape, line[name]["correction"])
        x0, x1, y0, y1 = kh9.edges(im)
        y0 = max(y0, 110)
        c, r = cam.pixel(x, y)
        inside = np.minimum(np.minimum(r - y0, y1 - r), np.minimum(c - x0, x1 - c))        # points to the nearest film edge
        if (inside > 0).mean() < 0.01:
            continue
        # trend of first degree of film against Landsat, in logarithms, from the whole overlap
        g = kh9.on_ground(im, cam, gx, gy)
        kh9.KEPT.clear()
        ok = np.isfinite(g) & np.isfinite(ref) & (g > 0) & (np.abs(gx - cx) < 30000) & (np.abs(gy - cy) < 30000)
        q = np.log(g[ok]) - np.log(ref[ok])
        A = np.stack([np.ones(q.size), (gx[ok] - cx) / 20000, (gy[ok] - cy) / 20000], 1)
        good = np.ones(q.size, bool)
        for _ in range(4):
            s = np.linalg.lstsq(A[good], q[good], rcond=None)[0]
            e = q - A @ s
            good = np.abs(e) < 2.5 * 1.4826 * np.median(np.abs(e[good])) + 1e-6
        z = ndi.map_coordinates(im, [r, c], order=1, cval=0) / np.exp(s[0] + s[1] * (x - cx) / 20000 + s[2] * (y - cy) / 20000)
        w = np.where(inside > 0, np.clip(inside / 150, 0.01, 1), 0).astype(np.float32)
        total += np.float32(w * z)
        weight += w
        used.append(name)
        del im
    return np.where(weight > 0, total / np.maximum(weight, 1e-6), np.nan), used


def pairs(folder, keyfile):
    """Eight pairs of squares. Order of the pairs, order inside a pair and the place of C in the square are random."""
    import secrets
    from PIL import Image
    folder = pathlib.Path(folder)
    folder.mkdir(parents=True, exist_ok=True)
    assert not list(folder.iterdir()), "folder not empty"
    seed = secrets.randbits(64)
    rng = np.random.default_rng(seed)
    key = {}
    for k, i in enumerate(rng.permutation(len(PAIRS))):
        first, second, kind = PAIRS[i]
        if kind == "west":
            dx, dy = -42.0 + rng.uniform(-2, 2), rng.uniform(-4, 4)
        else:
            a, b = rng.uniform(4, 9), rng.uniform(0, 2 * np.pi)
            dx, dy = a * np.cos(b), a * np.sin(b)
        cx, cy = mss.C[0] + 1000 * dx, mss.C[1] + 1000 * dy
        dates = [first, second] if rng.random() < 0.5 else [second, first]
        p, rec = f"p{k + 1}", dict(kind=kind, centre=[cx, cy], centre_km_from_C=[dx, dy])
        for side, op in zip("AB", dates):
            z, used = square(op, cx, cy)
            ok = np.isfinite(z)
            lo, hi = np.percentile(z[ok], [0.5, 99.5])
            v = np.where(ok, np.clip((z - lo) / (hi - lo), 0, 1) * 253 + 2, 0)
            Image.fromarray(np.uint8(v)).save(folder / f"{p}_{side}.png")
            m = mss.average(np.where(ok, v, np.nan), 4)
            Image.fromarray(np.uint8(np.nan_to_num(m))).save(folder / f"{p}_{side}_small.png")
            rec[side] = dict(operation=op, frames=used, seen=float(ok.mean()))
        key[p] = rec
        print(p, "written", flush=True)
    pathlib.Path(keyfile).write_text(json.dumps(dict(seed=seed, pairs=key), indent=1))


def judge():
    """The rule of Addendum 4, applied to review/marks_answer.json with the key review/marks_key.json."""
    import hashlib
    R = mss.ROOT / "review"
    raw = (R / "marks_key.json").read_bytes()
    assert hashlib.sha256(raw).hexdigest() == (R / "marks_key.sha256").read_text().split()[0], "this is not the key whose checksum was published"
    key, ans = json.loads(raw)["pairs"], json.loads((R / "marks_answer.json").read_text())
    marks = []
    for m in ans["marks"]:
        k = key[m["pair"]]
        x = k["centre"][0] + (m["column"] + 0.5) * STEP - SIDE / 2
        y = k["centre"][1] - (m["row"] + 0.5) * STEP + SIDE / 2
        centred = any(w in ("rays", "rings", "round spot") for w in m["centre_shown_by"])
        marks.append(dict(m, kind=k["kind"], operation=k[m["in_picture"]]["operation"], other_operation=k["B" if m["in_picture"] == "A" else "A"]["operation"],
                          east_km=(x - mss.C[0]) / 1000, north_km=(y - mss.C[1]) / 1000, from_C_km=float(np.hypot(x - mss.C[0], y - mss.C[1])) / 1000, counts=bool(centred and m["certainty_percent"] >= 50)))
    control = [m for m in marks if m["counts"] and m["kind"] != "target"]
    target = [m for m in marks if m["counts"] and m["kind"] == "target" and m["operation"] in ("100148", "200334", "300528")]
    new = []
    for i, a in enumerate(target):
        for b in target[i + 1:]:
            if a["pair"] != b["pair"] and np.hypot(a["east_km"] - b["east_km"], a["north_km"] - b["north_km"]) < 1.5:
                e, n = (a["east_km"] + b["east_km"]) / 2, (a["north_km"] + b["north_km"]) / 2
                new.append(dict(east_km=e, north_km=n, from_C_km=float(np.hypot(e, n))))
    near, far = any(v["from_C_km"] <= 8 for v in new), any(v["from_C_km"] > 12 for v in new)
    if not new or len(control) >= 2:
        result = "NO DATA"
    elif near and not far:
        result = "PASS"
    elif far and not near:
        result = "FAIL"
    else:
        result = "UNCLEAR"
    out = dict(result_for_test7=result, new_marks=new, marks_that_count_in_control_pairs=len(control), marks=marks, same_ground=ans.get("same_ground"), cloud_percent=ans.get("cloud_percent"))
    (mss.ROOT / "results/kh9_marks.json").write_text(json.dumps(out, indent=1))
    print("second part of Test 7:", result, "| new marks:", new, "| marks in control pairs:", len(control))
    for m in marks:
        print(m["pair"], m["kind"], "in", m["operation"], "not in", m["other_operation"], m["change"], "%.1f km E, %.1f km N, %.1f km from C" % (m["east_km"], m["north_km"], m["from_C_km"]), m["centre_shown_by"], m["certainty_percent"], "counts" if m["counts"] else "does not count")


if __name__ == "__main__":
    {"catalogue": catalogue, "lineup": lineup, "november": november, "pairs": pairs, "judge": judge}[sys.argv[1]](*sys.argv[2:])
