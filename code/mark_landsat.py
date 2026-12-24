"""If the KH-9 pictures show a new mark (Test 7, second part): the Landsat pictures of autumn and winter 1976 at its place, side by side.

    python code/mark_landsat.py LAT LON OUT.png        band 5, 24 by 24 km, 60 m, the same stretch in every picture

Written before the answer of the blind look was read. How the pictures are read, also fixed before: "in October yes" if the same form (round spot, ring or rays at the
same place, within 0.6 km) can be seen in at least half of those pictures of 10, 27 and 28 October that show the place; "no" if at least one of them shows the place and none
shows the form; "in December yes" if it can be seen on 2 December; everything else is "cannot tell". The author of the programs looks at them and knows the dates, so this step is not blind."""
import sys

import matplotlib.pyplot as plt
import numpy as np

import mss
import style

DATES = ["19761010", "19761027", "19761028", "19761202", "19761221"]
HALF = 12000


def main(lat, lon, out):
    from pyproj import Transformer
    x, y = Transformer.from_crs(4326, 32645, always_xy=True).transform(lon, lat)
    x, y = 60 * round(x / 60), 60 * round(y / 60)
    box = (x - HALF, y - HALF, x + HALF, y + HALF)
    fig, axs = plt.subplots(1, 5, figsize=(15, 3.6), layout="constrained")
    for ax, d in zip(axs, DATES):
        whole = None
        for f in sorted((mss.ROOT / "data/external/c2").glob(f"*_{d}_*_B5.TIF")):
            a = mss.clean(mss.read(f, box))
            whole = a if whole is None else np.where(np.isfinite(whole), whole, a)
        ax.set_title(f"{d[6:]}.{d[4:6]}.{d[:4]}")
        ax.set_xticks([-10, 0, 10])
        ax.set_yticks([-10, 0, 10])
        if whole is None or not np.isfinite(whole).any():
            continue
        m, s = np.nanmedian(whole), 1.4826 * np.nanmedian(np.abs(whole - np.nanmedian(whole)))
        ax.imshow((whole - m) / s, cmap="gray", vmin=-3, vmax=3, extent=[-12, 12, -12, 12], interpolation="none")
        ax.plot([-0.9, -0.3], [0, 0], color=style.ORANGE, lw=0.8)
        ax.plot([0.3, 0.9], [0, 0], color=style.ORANGE, lw=0.8)
    axs[0].set_ylabel("km")
    fig.savefig(out, dpi=130)


if __name__ == "__main__":
    main(float(sys.argv[1]), float(sys.argv[2]), sys.argv[3])
