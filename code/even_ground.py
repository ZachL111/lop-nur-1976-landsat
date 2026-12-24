"""Added after the verdict, for information only: how much does the place say if a natural patch can only lie on ground as even as this plain?

    python code/even_ground.py        needs the original of Test 5 for 27 October 1976; writes data/derived/even_ground.npz

For every point of a 1 km grid over the window of 80 by 75 km around the centre of the patch: the scatter of the brightness within 10 km, in percent of its mean, as Test 5 takes it.
Test 5 counts a place only if this is at most 16 %. code/summary.py works out from it which share of the even ground lies within 8 km of the target."""
import json

import numpy as np
from scipy import ndimage as ndi
from scipy.signal import fftconvolve

import lookalikes
import mss


def main():
    groups, _ = lookalikes.plan()
    v = next(g for g in groups.values() if any(x["id"] == "LM02_L1TP_151032_19761027_02_T2" for x in g))
    s = next(x for x in v if x["id"] == "LM02_L1TP_151032_19761027_02_T2")
    epsg, west, north, cols, rows = lookalikes.frame(v)
    assert epsg == 32645, epsg
    a = lookalikes.load(s)
    ok = np.isfinite(a)
    z = np.where(ok, a, 0).astype(float)
    r = int(np.ceil(10000 / lookalikes.PX))
    y, x = np.mgrid[-r:r + 1, -r:r + 1]
    disc = (np.hypot(x, y) * lookalikes.PX / 1000 <= mss.INNER).astype(float)
    n, m, q = (fftconvolve(k, disc, mode="same") for k in (ok.astype(float), z, z * z))
    mean = m / np.maximum(n, 1)
    spread = 100 * np.sqrt(np.maximum(q / np.maximum(n, 1) - mean ** 2, 0)) / np.maximum(mean, 1e-6)
    spread[n / disc.sum() < 0.9] = np.nan
    gx, gy = mss.C[0] + 1000.0 * np.arange(-40, 41), mss.C[1] + 1000.0 * np.arange(-37, 38)
    i, j = np.round((north - gy) / lookalikes.PX).astype(int), np.round((gx - west) / lookalikes.PX).astype(int)
    out = spread[np.ix_(np.clip(i, 0, spread.shape[0] - 1), np.clip(j, 0, spread.shape[1] - 1))]
    np.savez_compressed(mss.KEPT / "even_ground.npz", east=gx, north=gy, spread_pct=np.round(out, 2).astype(np.float32))
    print("points", out.size, "with a value", int(np.isfinite(out).sum()), "even", int((out <= 16).sum()), f"at the centre {out[37, 40]:.1f} %")


if __name__ == "__main__":
    main()
