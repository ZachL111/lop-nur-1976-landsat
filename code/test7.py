"""Test 7: where was the test of 17 November 1976? Three parts, each judged on its own, then put together (section 3 and Addenda 2 and 4 of PREDICTIONS.md).

    python code/test7.py        reads data/manual_points.json (records), results/kh9_blind.json (first reading of the KH-9 frames)
                                and results/kh9_marks.json (new marks between September 1976 and 1977); writes results/test7_records.json

If the second KH-9 part finds a new mark, results/kh9_marks_landsat.json must say what the Landsat pictures of October 1976 show at its place:
{"mark_in_october": "yes" | "no" | "cannot tell", "mark_in_december": "yes" | "no" | "cannot tell", "why": "..."}"""
import json

import numpy as np

import mss

R = mss.ROOT / "results"


def records():
    from pyproj import Transformer
    to = Transformer.from_crs(4326, 32645, always_xy=True)
    pts = json.loads((mss.ROOT / "data/manual_points.json").read_text())["points"]
    for p in pts:
        x, y = to.transform(p["lon"], p["lat"])
        p["km_from_C"] = float(np.hypot(x - mss.C[0], y - mss.C[1]) / 1000)
    own = [p for p in pts if p["for_1976"] and not p["seismic"]]
    near = [p for p in own if p["km_from_C"] <= 8]
    far = [p for p in own if p["km_from_C"] > 12 and p["accuracy_km"] is not None and p["accuracy_km"] <= 3]
    return pts, "UNCLEAR" if near and far else "PASS" if near else "FAIL" if far else "NO DATA"


def second_part():
    m = json.loads((R / "kh9_marks.json").read_text())
    res, number = m["result_for_test7"], {"PASS": 10.0, "FAIL": 0.1}.get(m["result_for_test7"], 1.0)
    f = R / "kh9_marks_landsat.json"
    if res in ("PASS", "FAIL", "UNCLEAR"):
        check = json.loads(f.read_text())
        if check["mark_in_october"] == "yes":
            res, number = "NO DATA", 1.0                      # the mark is older than 17 November: it does not count
        elif not (check["mark_in_october"] == "no" and check["mark_in_december"] == "yes"):
            number = {"PASS": 5.0, "FAIL": 0.2}.get(res, 1.0)
    return res, number


def together(parts):
    """The rule of Addendum 4: a contradiction is UNCLEAR; at least one PASS and no FAIL is PASS, and the other way round."""
    said = {r for r, _ in parts}
    if {"PASS", "FAIL"} <= said:
        return "UNCLEAR", 1.0
    if "PASS" in said:
        return "PASS", max(n for r, n in parts if r == "PASS")
    if "FAIL" in said:
        return "FAIL", min(n for r, n in parts if r == "FAIL")
    return ("UNCLEAR" if "UNCLEAR" in said else "NO DATA"), 1.0


def main():
    pts, rec = records()
    first = json.loads((R / "kh9_blind.json").read_text())["result_for_test7"]
    second, number = second_part()
    parts = {"written records": (rec, {"PASS": 10.0, "FAIL": 0.1}.get(rec, 1.0)), "KH-9, 20 November 1976": (first, {"PASS": 10.0, "FAIL": 0.1}.get(first, 1.0)), "KH-9, September 1976 against 1977": (second, number)}
    result, number = together(parts.values())
    key = "; ".join(f"{k}: {v[0]}" for k, v in parts.items())
    (R / "test7_records.json").write_text(json.dumps(dict(result=result, number=number, key_number=key, parts={k: v[0] for k, v in parts.items()}, points=pts), indent=1))
    print("Test 7:", result, number, "|", key)
    for p in pts:
        print(f"  {p['label']}: {p['km_from_C']:.1f} km from C", "(seismic)" if p["seismic"] else "")


if __name__ == "__main__":
    main()
