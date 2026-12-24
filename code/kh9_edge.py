"""A check made after Test 8, not part of any rule: is the patch still in the film of 20 November 1976 without the bright strip along its southern edge?

    python code/kh9_edge.py        reads data/derived/kh9_change.npz, writes results/kh9_edge.json

The film is too bright near that edge along its whole length, and the edge runs through the patch. So the strip is left out step by step, once with
the film as it is and once after the mean profile across the film, taken from ground more than 22 km east or west of C, has been removed."""
import json

import numpy as np

import mss


def main():
    z = np.load(mss.ROOT / "data/derived/kh9_change.npz")
    x, y = mss.axes(z["direct"].shape, z["box"])
    x, y = (x - mss.C[0]) / 1000, (y - mss.C[1]) / 1000
    if x.ndim == 1:
        x, y = np.meshgrid(x, y)
    r = np.hypot(x, y)
    level = float(np.nanmean(z["landsat"][r < 10]))
    film, land = 100 * z["direct"] / level, 100 * z["pattern"] / level
    seen = np.isfinite(film)
    south, north = (np.array([f(y[seen[:, j], j]) if seen[:, j].any() else np.nan for j in range(film.shape[1])]) for f in (np.min, np.max))
    d, u = y - south[None], north[None] - y                     # km from the southern and the northern edge of the film
    step = np.arange(0, 26, 0.5)
    k = np.clip(np.digitize(d, step) - 1, 0, len(step) - 2)
    far = seen & (np.abs(x) > 22) & (np.abs(x) < 40)            # the trend of the comparison was fitted within 40 km
    profile = np.array([np.nanmedian(film[far & (k == b)]) if (far & (k == b)).sum() > 30 else np.nan for b in range(len(step) - 1)])
    out = dict(film_change_far_from_the_patch_by_distance_from_the_edge_pct=[[float(step[b]), float(profile[b])] for b in range(16)], rows=[])
    p = np.where(np.isfinite(land) & (r < 22), land, 0.0)
    for name, a in (("as it is", film), ("profile across the film removed", film - profile[k])):
        for cut in (0, 1, 2, 3, 4):
            q = seen & (np.abs(x) < 22) & (d > cut) & (u > 1) & np.isfinite(a)
            A, b = np.c_[p[q], np.ones(q.sum())], a[q]
            for _ in range(4):
                c = np.linalg.lstsq(A, b, rcond=None)[0]
                e = b - A @ c
                g = np.abs(e) < 3 * 1.4826 * np.median(np.abs(e - np.median(e)))
                A, b = A[g], b[g]
            inner, ring = (seen & m & (d > cut) & np.isfinite(a) & np.isfinite(land) for m in (r < 10, (r >= 14) & (r < 22)))
            out["rows"].append(dict(film=name, left_out_km=cut, strength=float(c[0]), contrast_pct=float(a[inner].mean() - a[ring].mean()), landsat_2_december_same_ground_pct=float(land[inner].mean() - land[ring].mean())))
    for w in out["rows"]:
        print(f"{w['film']:32s} first {w['left_out_km']} km left out: s = {w['strength']:+.2f}, contrast {w['contrast_pct']:+.1f} %, Landsat of 2 December on the same ground {w['landsat_2_december_same_ground_pct']:+.1f} %")
    K = [w["contrast_pct"] for w in out["rows"]]
    L = [w["landsat_2_december_same_ground_pct"] for w in out["rows"]]
    out["contrast_range_pct"], out["landsat_range_pct"] = [min(K), max(K)], [min(L), max(L)]
    out["strength_range"] = [min(w["strength"] for w in out["rows"]), max(w["strength"] for w in out["rows"])]
    (mss.ROOT / "results/kh9_edge.json").write_text(json.dumps(out, indent=1))
    print("contrast", [round(v, 1) for v in out["contrast_range_pct"]], "strength", [round(v, 2) for v in out["strength_range"]], "Landsat", [round(v, 1) for v in out["landsat_range_pct"]])
    print("far from the patch, by distance from the edge:", [(a, round(b, 1)) for a, b in out["film_change_far_from_the_patch_by_distance_from_the_edge_pct"][:10]])


if __name__ == "__main__":
    main()
