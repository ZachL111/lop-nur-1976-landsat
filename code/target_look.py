"""For information only, not part of any rule: the place of the round spot of 11 September 1976 (second blind look, strip q13) in all film pictures that hold it.

    python code/target_look.py OUT.png        10 by 10 km around the spot, one picture for each date

Written before the answer of the third blind look was in, run after it. The author of the programs looks at the pictures and knows the dates."""
import json
import sys

import matplotlib.pyplot as plt
import numpy as np

import kh9_marks
import mss
import style

DATES = [("300532", "11 Sep 1976"), ("100148", "24 Jul 1977"), ("300528", "16 Sep 1977"), ("100094", "25 Mar 1978"), ("200490", "11 May 1978"), ("200434", "5 May 1979"), ("200676", "6 Jun 1979")]


def main(out):
    spot = next(m for m in json.loads((mss.ROOT / "results/kh9_blind.json").read_text())["marks"] if m["counts"])
    fig, axs = plt.subplots(2, 4, figsize=(13, 6.8), layout="constrained")
    for ax in axs.flat:
        ax.axis("off")
    for ax, (op, name) in zip(axs.flat, DATES):
        z, used = kh9_marks.square(op, spot["east"], spot["north"])
        n = z.shape[0] // 2
        h = int(5000 / kh9_marks.STEP)
        z = z[n - h:n + h, n - h:n + h]
        print(name, "seen", round(float(np.isfinite(z).mean()), 2), used if isinstance(used, (list, tuple)) else "", flush=True)
        ax.set_title(name)
        if np.isfinite(z).mean() < 0.2:
            continue
        lo, hi = np.nanpercentile(z, [1, 99.7])
        ax.imshow(z, cmap="gray", vmin=lo, vmax=hi, extent=[-5, 5, -5, 5], interpolation="none")
        ax.plot([-0.95, -0.6], [0, 0], color=style.ORANGE, lw=0.9)
        ax.plot([0.6, 0.95], [0, 0], color=style.ORANGE, lw=0.9)
    fig.savefig(out, dpi=150)


if __name__ == "__main__":
    main(sys.argv[1])
