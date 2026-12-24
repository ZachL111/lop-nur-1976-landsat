"""The key of the second blind look was lost in a restart of the computer and recovered from the pictures that the session had been shown.
This program checks the recovered key: every small strip in review/kh9_strips must be, point for point, the part of the film frame that the key names.

    python tools/check_strips.py            needs the previews (python code/fetch.py kh9)"""
import json
import pathlib
import sys

import numpy as np
from PIL import Image

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "code"))
import kh9
import mss

key = json.loads((ROOT / "review/kh9_key.json").read_text())["strips"]
bad = 0
for q, k in sorted(key.items()):
    im = kh9.picture(k["frame"])
    w, h = k["size"]
    s = mss.average(im[k["first_row"]:k["first_row"] + h, k["first_column"]:k["first_column"] + w], 5)
    lo, hi = np.percentile(s, [0.5, 99.5])
    a = np.uint8(np.clip((s - lo) / (hi - lo), 0, 1) * 255)
    b = np.asarray(Image.open(ROOT / f"review/kh9_strips/{q}_small.png"))
    same = a.shape == b.shape and np.array_equal(a, b)
    bad += not same
    print(q, k["frame"], "the same point for point" if same else "DIFFERENT")
print(len(key), "strips,", bad, "different")
sys.exit(bool(bad))
