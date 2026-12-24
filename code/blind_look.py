"""Test 6: a look by someone who does not know.

    python code/blind_look.py make FOLDER    the usable pictures under random names, with sun heights only; the key goes to FOLDER_key.json next to the folder, its checksum to review/blind_key.sha256
    python code/blind_look.py judge          reads review/blind_answer.json and review/blind_key.json, applies the rule, writes results/test6_blind.json"""
import csv
import hashlib
import json
import pathlib
import secrets
import sys

import numpy as np

import mss
import place

REVIEW = mss.ROOT / "review"


def make(folder):
    folder = pathlib.Path(folder)
    folder.mkdir(parents=True)
    good = [x for x in json.loads((mss.ROOT / "results/place.json").read_text())["scenes"] if x["usable"]]
    order = sorted(good, key=lambda x: secrets.token_hex(8))
    key = {}
    with open(folder / "list.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["picture", "sun_height_degrees"])
        for n, x in enumerate(order, 1):
            name = f"p{n:02d}"
            key[name] = x["id"]
            np.save(folder / f"{name}.npy", place.load(x["id"]))
            w.writerow([name, round(x["sun"], 1)])
    text = json.dumps(key, indent=0)
    pathlib.Path(str(folder) + "_key.json").write_text(text)
    REVIEW.mkdir(exist_ok=True)
    (REVIEW / "blind_key.sha256").write_text(hashlib.sha256(text.encode()).hexdigest() + "\n")
    print(len(key), "pictures; checksum of the key", hashlib.sha256(text.encode()).hexdigest())


def judge():
    raw = (REVIEW / "blind_key.json").read_text()
    assert hashlib.sha256(raw.encode()).hexdigest() == (REVIEW / "blind_key.sha256").read_text().strip(), "the key is not the one that was fixed before"
    key = json.loads(raw)
    day = {k: v[17:25] for k, v in key.items()}
    areas = sorted(json.loads((REVIEW / "blind_answer.json").read_text())["areas"], key=lambda a: a["rank"])
    w, s, e, n = mss.WINDOW
    cx, cy = (mss.C[0] - w) / 1000, (n - mss.C[1]) / 1000
    out = []
    for a in areas:
        days = sorted({day[p] for p in a["pictures"]})
        km = float(np.hypot(a["x_km"] - cx, a["y_km"] - cy))
        both = {"19761202", "19761221"} <= set(days)
        out.append(dict(rank=a["rank"], km_from_C=km, sign=a["sign"], diameter_km=a["diameter_km"], dates=days, both_december=both, other_dates=len(set(days) - {"19761202", "19761221"}),
                        fits=bool(a["rank"] <= 3 and km <= 5 and a["sign"] == "brighter" and both and len(set(days) - {"19761202", "19761221"}) <= 2)))
    res = "PASS" if any(a["fits"] for a in out) else ("FAIL" if not any(a["km_from_C"] <= 10 and a["sign"] == "brighter" and a["both_december"] for a in out) else "UNCLEAR")
    (mss.ROOT / "results/test6_blind.json").write_text(json.dumps(dict(centre_km=[cx, cy], areas=out, result=res), indent=1))
    for a in out:
        print(a)
    print("Test 6:", res)


if __name__ == "__main__":
    {"make": make, "judge": judge}[sys.argv[1]](*sys.argv[2:])
