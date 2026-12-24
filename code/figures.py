"""All figures of the paper, from the derived grids and the results.

    python code/figures.py              all of them
    python code/figures.py map dates    only these"""
import csv
import datetime as dt
import json
import sys
import warnings

import matplotlib.dates as mdates
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Circle, Ellipse

import mss
import place
import style
from style import AQUA, BLUE, CHANGE, HAIR, INK, ORANGE, SOFT

warnings.filterwarnings("ignore")
OUT, RES = mss.ROOT / "figures", mss.ROOT / "results"
load = lambda name: json.loads((RES / name).read_text())
SC = {s["id"]: s for s in mss.scenes()}
W, S, E, N = mss.WINDOW
EXTENT = [(W - mss.C[0]) / 1000, (E - mss.C[0]) / 1000, (S - mss.C[1]) / 1000, (N - mss.C[1]) / 1000]


def km(lat, lon):
    from pyproj import Transformer
    x, y = Transformer.from_crs("EPSG:4326", "EPSG:32645", always_xy=True).transform(lon, lat)
    return (x - mss.C[0]) / 1000, (y - mss.C[1]) / 1000


def change_map(name, ref, r, level, k=4):
    d = mss.change(place.load(name), ref, r)[0]
    return 100 * mss.average(d, k) / level


def frame(ax, half=30, ticks=True):
    ax.set_xlim(-half, half)
    ax.set_ylim(-half, half)
    ax.set_aspect("equal")
    ax.set_xticks([-20, 0, 20] if ticks else [])
    ax.set_yticks([-20, 0, 20] if ticks else [])
    for s in ax.spines.values():
        s.set_visible(True)


def fig_map():
    ref = place.load(place.REF)
    r = mss.distance(ref.shape)
    level = float(np.nanmean(ref[r < mss.INNER]))
    dec = place.load(place.DEC2)
    gain, base, _ = mss.line(dec, ref, r > mss.FAR)
    fig, axs = plt.subplots(1, 3, figsize=(7.1, 2.9), layout="constrained")
    for ax, a, t in zip(axs, (ref, (dec - base) / gain), ("a  27 October 1976", "b  2 December 1976")):
        ax.imshow(a, extent=EXTENT, cmap="gray", vmin=45, vmax=115, interpolation="none")
        frame(ax)
        ax.set_title(t)
    ax = axs[2]
    im = ax.imshow(change_map(place.DEC2, ref, r, level, 2), extent=EXTENT, cmap=CHANGE, vmin=-20, vmax=20, interpolation="none")
    frame(ax)
    ax.set_title("c  Change, b against a")
    for q in mss.RING + (mss.INNER,):
        ax.add_patch(Circle((0, 0), q, fill=False, ec=INK, lw=0.7, ls="-" if q == mss.INNER else (0, (3, 2))))
    axs[0].set_ylabel("km north of C")
    for a in axs:
        a.set_xlabel("km east of C")
    fig.colorbar(im, ax=axs, shrink=0.75, pad=0.01, label="change in %")
    style.save(fig, OUT / "fig1_patch.png")


def fig_places():
    ref = place.load(place.REF)
    r = mss.distance(ref.shape)
    level = float(np.nanmean(ref[r < mss.INNER]))
    fig, ax = plt.subplots(figsize=(4.6, 4.1), layout="constrained")
    im = ax.imshow(change_map(place.DEC2, ref, r, level, 4), extent=EXTENT, cmap=CHANGE, vmin=-20, vmax=20, interpolation="none", alpha=0.75)
    ax.add_patch(Circle((0, 0), mss.INNER, fill=False, ec=INK, lw=0.8))
    pts = load("test7_records.json")["points"]
    for p in pts:
        x, y = km(p["lat"], p["lon"])
        ax.plot(x, y, marker=p["marker"], ms=6, mew=1.4, color=p["color"], mec=p["color"], mfc="none" if p["marker"] in "os^" else p["color"], zorder=5)
        ax.annotate(p["label"], (x, y), xytext=p["offset"], textcoords="offset points", fontsize=6.6, color=INK, ha=p.get("ha", "left"), va="center", path_effects=style.halo(), zorder=6)
        if "ellipse" in p:
            a, b, az = p["ellipse"]
            ax.add_patch(Ellipse((x, y), 2 * b, 2 * a, angle=-az, fill=False, ec=p["color"], lw=0.9, ls=(0, (3, 2))))
    ax.set_xlim(-33, 24)
    ax.set_ylim(-27, 18)
    ax.set_aspect("equal")
    ax.set_xlabel("km east of C")
    ax.set_ylabel("km north of C")
    fig.colorbar(im, ax=ax, shrink=0.7, label="change on 2 December 1976 in %")
    style.save(fig, OUT / "fig2_places.png")


DATES = ["LM01_L1TP_151032_19730101", "LM01_L1TP_151032_19730630", "LM02_L1TP_151032_19761027", "LM02_L1TP_151032_19761202", "LM02_L1TP_152032_19761221", "LM02_L1TP_152032_19770213", "LM02_L1TP_151032_19770320", "LM02_L1TP_151032_19770407", "LM02_L1TP_151032_19770811", "LM03_L1TP_151031_19781113"]


def fig_dates():
    use = {x["id"]: x for x in load("place.json")["scenes"]}
    controls = [n for n, x in use.items() if x["group"] == "control" and x["usable"] and (x["seen"] or 0) > 0.2]
    ref = place.load(place.REF)
    r = mss.distance(ref.shape)
    level = float(np.nanmean(ref[r < mss.INNER]))
    maps = {n: change_map(n, ref, r, level) for n in controls}
    fig, axs = plt.subplots(2, 5, figsize=(7.1, 3.35), layout="constrained")
    for ax, d in zip(axs.ravel(), DATES):
        n = next((x for x in use if x.startswith(d)), None)
        if n is None:
            n = next(x for x in use if d[-8:] in x and use[x]["usable"])
        day = use[n]["time"][:10]
        base = np.nanmedian(np.stack([maps[m] for m in controls if use[m]["time"][:10] != day]), axis=0)
        im = ax.imshow(change_map(n, ref, r, level) - base, extent=EXTENT, cmap=CHANGE, vmin=-20, vmax=20, interpolation="none")
        ax.set_facecolor("#cfcfcf")
        ax.add_patch(Circle((0, 0), mss.INNER, fill=False, ec=INK, lw=0.6))
        frame(ax, 26, False)
        ax.set_title(f"{dt.date.fromisoformat(day):%-d %b %Y}, sun {use[n]['sun']:.0f}°", fontsize=6.6)
    fig.colorbar(im, ax=axs, shrink=0.7, pad=0.01, label="against the median of\nall control pictures, %")
    style.save(fig, OUT / "fig3_dates.png")


def fig_time():
    best = {}
    for x in load("place.json")["scenes"]:
        s = x.get("strength")
        if x["usable"] and s is not None and np.isfinite(s) and x["clear_within_12km"] >= 0.1:
            d = x["time"][:10]
            if d not in best or x["clear_within_12km"] > best[d]["clear_within_12km"]:
                best[d] = x
    fig, axs = plt.subplots(1, 2, figsize=(7.1, 2.5), width_ratios=[2.2, 1], layout="constrained", sharey=True)
    for ax in axs:
        ax.axhline(0, color=HAIR, lw=0.8, zorder=0)
        ax.axvline(dt.datetime(1976, 11, 17), color=ORANGE, lw=1, zorder=0)
        for low, c, lab in ((True, BLUE, "sun below 30°"), (False, AQUA, "sun 30° and higher")):
            q = [x for x in best.values() if (x["sun"] < 30) == low]
            t = [dt.datetime.fromisoformat(x["time"][:10]) for x in q]
            ax.errorbar(t, [x["strength"] for x in q], yerr=[x["strength_error"] or np.nan for x in q], fmt="o" if low else "s", ms=4, color=c, ecolor=c, elinewidth=0.7, capsize=0, label=lab, zorder=3)
        ax.set_ylim(-0.75, 1.35)
    axs[0].set_xlim(dt.datetime(1972, 8, 1), dt.datetime(1979, 2, 1))
    axs[1].set_xlim(dt.datetime(1976, 9, 20), dt.datetime(1977, 10, 1))
    axs[0].xaxis.set_major_locator(mdates.YearLocator())
    axs[0].xaxis.set_major_formatter(mdates.DateFormatter("%Y"))
    axs[1].xaxis.set_major_locator(mdates.MonthLocator(bymonth=[10, 12, 2, 4, 6, 8]))
    axs[1].xaxis.set_major_formatter(mdates.DateFormatter("%b"))
    axs[0].set_ylabel("strength of the pattern\n(2 December 1976 = 1)")
    axs[0].set_title("a  All dates")
    axs[1].set_title("b  Around the test")
    axs[0].legend(loc="upper left")
    axs[0].annotate("test", (dt.datetime(1976, 11, 17), 1.25), xytext=(-4, 0), textcoords="offset points", ha="right", color=ORANGE, fontsize=7)
    style.save(fig, OUT / "fig4_time.png")


def fig_colour():
    j = load("test4_snow.json")
    wl = [0.55, 0.65, 0.75, 0.95]
    g, silt, snow = (np.array(j[k]) for k in ("ground", "silt", "snow"))
    fig, axs = plt.subplots(1, 2, figsize=(5.6, 2.4), sharey=True, layout="constrained")
    for ax, (d, x) in zip(axs, j["dates"].items()):
        ax.errorbar(wl, 100 * np.array(x["change"]), yerr=100 * np.array(x["control_sd"]), fmt="o", ms=5, color=INK, elinewidth=0.9, label="measured", zorder=4)
        ax.plot(wl, 100 * x["as_it_is"]["silt_share"] * (silt - g), "-", color=ORANGE, label="silt")
        ax.plot(wl, 100 * x["as_it_is"]["snow_share"] * (snow - g), "--", color=BLUE, label="snow")
        ax.set_title(f"{dt.date.fromisoformat(d):%-d %B %Y}")
        ax.set_xlabel("wavelength in µm")
        ax.set_xticks(wl)
        ax.set_ylim(0, 2.6)
    axs[0].set_ylabel("change in reflectance,\npercentage points")
    axs[0].legend(loc="lower right")
    style.save(fig, OUT / "fig5_colour.png")


ALL = dict(map=fig_map, places=fig_places, dates=fig_dates, time=fig_time, colour=fig_colour)

if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    for k in sys.argv[1:] or ALL:
        ALL[k]()
        print("figure", k)
