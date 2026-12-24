"""Test 1: is the change in the original files, in both processings?   Writes results/test1_files.json"""
import json

import numpy as np

import mss

OUT = mss.ROOT / "results/test1_files.json"


def main():
    res = {"rule": {"pass": [7.3, 11.3], "fail_below": 4.6}}
    files = {"collection2": ("c2", "20200907_02", "20200907_02"), "collection1": ("c1", "20180424_01", "20180425_01")}
    for name, (folder, pa, pb) in files.items():
        res[name] = {}
        for band in ("B5", "B4", "B6", "B7"):
            pic = [mss.read(mss.ROOT / f"data/external/{folder}/LM02_L1TP_151032_{d}_{p}_T2_{band}.TIF") for d, p in (("19761027", pa), ("19761202", pb))]
            for step in ("as_they_are", "bad_points_out"):
                b, a = (mss.average(mss.clean(x) if step == "bad_points_out" else x, 2) for x in pic)
                r = mss.distance(b.shape)
                i, j, peak = mss.offset(a, b)
                d, gain, base, scatter = mss.change(mss.move(a, i, j), b, r)
                k, seen = mss.contrast(d, b, r)
                res[name].setdefault(step, {})[band] = dict(contrast_pct=k, seen=seen, shift=[i, j], peak=peak, gain=gain, base=base, scatter=scatter, level=float(np.nanmean(b[r < 10])))
    ks = [res[n]["as_they_are"]["B5"]["contrast_pct"] for n in files]
    res["result"] = "PASS" if all(7.3 <= k <= 11.3 for k in ks) else ("FAIL" if min(ks) < 4.6 else "UNCLEAR")
    OUT.write_text(json.dumps(res, indent=1))
    for n in files:
        for s, v in res[n].items():
            print(n, s, "  ".join(f"{b} {x['contrast_pct']:+.2f} % (shift {x['shift']}, scatter {x['scatter']:.1f})" for b, x in v.items()))
    print("Test 1:", res["result"])


if __name__ == "__main__":
    main()
