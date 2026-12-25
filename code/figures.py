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
from scipy import ndimage as ndi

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
    fig, ax = plt.subplots(figsize=(4.6, 3.5), layout="constrained")
    im = ax.imshow(change_map(place.DEC2, ref, r, level, 4), extent=EXTENT, cmap=CHANGE, vmin=-20, vmax=20, interpolation="none", alpha=0.75)
    ax.add_patch(Circle((0, 0), mss.INNER, fill=False, ec=INK, lw=0.8))
    where = {"GZ-2, air drop marker, 1970": ((4, 10), "right"), "GZ-3, tower, 1966": ((7, -4), "left"), "Airburst centre G0": ((2, -10), "left"), "First test, 1964": ((-2, 9), "left"), "Test of 27 June 1973": ((7, 4), "left"),
             "Seismic, bulletin 1995": ((-7, 5), "right"), "Seismic, Gupta 1995": ((9, 0), "left"), "Seismic, NEIS": ((-7, 0), "right"), "Seismic, bulletin today": ((0, 9), "center"), "Seismic, British study": ((7, -5), "left")}
    today = next(r for r in csv.DictReader(open(mss.ROOT / "data/seismic_positions.csv")) if r["source"] == "ISC Bulletin, computed anew")
    area = [float(today[k]) for k in ("half_axis_long_km", "half_axis_short_km", "long_axis_from_north_deg")]
    names = {"NEIS": "Seismic, NEIS", "ISC Bulletin, computed anew": "Seismic, bulletin today", "British study (AWE)": "Seismic, British study"}
    more = [dict(label=names[r["source"]], lat=r["lat"], lon=r["lon"], seismic=True, ellipse=area if r["source"] == today["source"] else None) for r in load("seismic.json")["rows"] if r["test"] == "1976-11-17" and r["source"] in names]
    assert len(more) == 3
    for p in load("test7_records.json")["points"] + more:
        x, y = km(p["lat"], p["lon"])
        c = BLUE if p["seismic"] else INK
        label = {"Seismic, bulletin": "Seismic, bulletin 1995"}.get(p["label"], p["label"])
        ax.plot(x, y, marker="x" if p["seismic"] else "o", ms=6, mew=1.4, color=c, mfc="none", zorder=5)
        off, ha = where.get(label, ((6, 0), "left"))
        ax.annotate(label, (x, y), xytext=off, textcoords="offset points", fontsize=6.6, color=INK, ha=ha, va="center", path_effects=style.halo(), zorder=6)
        if p.get("ellipse_95") or p.get("ellipse"):
            a, b, az = p.get("ellipse_95") or p["ellipse"]
            ax.add_patch(Ellipse((x, y), 2 * b, 2 * a, angle=-az, fill=False, ec=c, lw=0.9, ls=(0, (3, 2)) if a < 20 else (0, (1, 1.5))))
    ax.set_xlim(-33, 24)
    ax.set_ylim(-27, 18)
    ax.set_aspect("equal")
    ax.set_xlabel("km east of C")
    ax.set_ylabel("km north of C")
    fig.colorbar(im, ax=ax, shrink=0.7, label="change on 2 December 1976 in %")
    style.save(fig, OUT / "fig6_places.png")


DATES = ["LM01_L1TP_151032_19730101", "LM01_L1TP_151032_19730612", "LM01_L1TP_151032_19730630", "LM02_L1TP_152032_19761010", "LM02_L1TP_151032_19761027", "LM02_L1TP_151032_19761202",
         "LM02_L1TP_152032_19761221", "LM02_L1TP_152032_19770213", "LM02_L1TP_151032_19770407", "LM02_L1TP_151032_19770531", "LM02_L1TP_151032_19770916", "LM02_L1TP_151031_19781122"]


def fig_dates():
    use = {x["id"]: x for x in load("place.json")["scenes"]}
    controls = [n for n, x in use.items() if x["group"] == "control" and x["usable"] and (x["seen"] or 0) > 0.2]
    ref = place.load(place.REF)
    r = mss.distance(ref.shape)
    level = float(np.nanmean(ref[r < mss.INNER]))
    maps = {n: change_map(n, ref, r, level) for n in controls}
    fig, axs = plt.subplots(2, 6, figsize=(7.1, 2.95), layout="constrained")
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
        ax.set_title(f"{'abcdefghijkl'[DATES.index(d)]}  {dt.date.fromisoformat(day):%-d %b %Y}, {use[n]['sun']:.0f}°", fontsize=6.2)
    fig.colorbar(im, ax=axs, shrink=0.7, pad=0.01, label="against the median of\nall control pictures, %")
    style.save(fig, OUT / "fig3_dates.png")


def fig_time():
    best = {}
    for x in load("place.json")["scenes"]:
        s = x.get("strength")
        if x["usable"] and s is not None and np.isfinite(s):
            d = x["time"][:10]
            if d not in best or x["clear_within_12km"] > best[d]["clear_within_12km"]:
                best[d] = x
    fig, axs = plt.subplots(1, 2, figsize=(7.1, 2.5), width_ratios=[2.2, 1], layout="constrained", sharey=True)
    for ax in axs:
        ax.axhline(0, color=HAIR, lw=0.8, zorder=0)
        ax.axvline(dt.datetime(1976, 11, 17), color=ORANGE, lw=1, zorder=0)
        for low, few, c, lab in ((True, False, BLUE, "sun below 30°"), (False, False, AQUA, "sun 30° and higher"), (True, True, BLUE, "the same, little ground seen"), (False, True, AQUA, None)):
            q = [x for x in best.values() if (x["sun"] < 30) == low and (x["clear_within_12km"] < 0.1) == few and x["strength_error"]]
            if not q:
                continue
            t = [dt.datetime.fromisoformat(x["time"][:10]) for x in q]
            ax.errorbar(t, [x["strength"] for x in q], yerr=[x["strength_error"] or np.nan for x in q], fmt="o" if low else "s", ms=4, color=c, mfc="white" if few else c, ecolor=c, elinewidth=0.7, capsize=0, label=lab, zorder=2 if few else 3)
        ax.set_ylim(-0.75, 1.45)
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
    style.save(fig, OUT / "fig2_colour.png")


def fig_kh9():
    """20 November 1976 (KH-9 film) and 2 December 1976 (Landsat), both against Landsat of 27 October, on the ground that the film holds."""
    z = np.load(mss.ROOT / "data/derived/kh9_change.npz")
    w, s, e, n = z["box"]
    x, y = mss.axes(z["direct"].shape, z["box"])
    x, y = (x - mss.C[0]) / 1000, (y - mss.C[1]) / 1000
    r = np.hypot(x, y)
    level = float(np.nanmean(z["landsat"][r < mss.INNER]))
    film, land = 100 * z["direct"] / level, 100 * z["pattern"] / level
    seen = np.isfinite(film)
    ext = [(w - mss.C[0]) / 1000, (e - mss.C[0]) / 1000, (s - mss.C[1]) / 1000, (n - mss.C[1]) / 1000]
    fig, axs = plt.subplots(1, 3, figsize=(7.1, 2.6), layout="constrained", width_ratios=[1, 1, 0.95])

    def even(a):
        """Means over about 1 km, only where the film shows ground."""
        ok = np.isfinite(a)
        k = ndi.uniform_filter(ok.astype(float), 5)
        return np.where(seen & (k > 0.4), ndi.uniform_filter(np.where(ok, a, 0.0), 5) / np.maximum(k, 1e-3), np.nan)
    for ax, a, t in zip(axs, (even(film), even(land)), ("a  20 Nov 1976, KH-9", "b  2 Dec 1976, Landsat")):
        im = ax.imshow(a, extent=ext, cmap=CHANGE, vmin=-20, vmax=20, interpolation="none")
        ax.set_facecolor("#e6e6e6")
        ax.add_patch(Circle((0, 0), mss.INNER, fill=False, ec=INK, lw=0.7))
        ax.plot(0, 0, "+", color=INK, ms=6)
        ax.set_xlim(-25, 25)
        ax.set_ylim(-10, 27)
        ax.set_aspect("equal")
        ax.set_title(t)
        ax.set_xlabel("km east of C")
    axs[0].set_ylabel("km north of C")
    fig.colorbar(im, ax=axs[:2], shrink=0.8, pad=0.01, label="change against 27 October 1976 in %")
    ax = axs[2]
    edge = np.arange(0, 31, 2)
    for a, c, lab in ((film, ORANGE, "20 November"), (land, BLUE, "2 December")):
        m = [np.nanmean(a[seen & np.isfinite(land) & (r >= q) & (r < q + 2)]) for q in edge[:-1]]
        ax.plot(edge[:-1] + 1, m, "o-", ms=3.5, color=c, label=lab)
    ax.axhline(0, color=HAIR, lw=0.8, zorder=0)
    ax.axvline(mss.INNER, color=HAIR, lw=0.8, zorder=0)
    ax.set_xlabel("km from C")
    ax.set_ylabel("mean change in %")
    ax.set_title("c  By distance")
    ax.legend(loc="upper right")
    style.save(fig, OUT / "fig5_kh9.png")


def fig_target():
    """The range's target circle in the film, 4 by 4 km."""
    z = np.load(mss.ROOT / "data/derived/target.npz")
    step, half = float(z["step"]), 2.0
    days = [k for k in z.files if k not in ("centre", "step")]
    fig, axs = plt.subplots(1, 3, figsize=(7.1, 2.55), layout="constrained")
    for ax, day, letter in zip(axs, days, "abc"):
        a = z[day].astype(float)
        n, h = a.shape[0] // 2, int(1000 * half / step)
        a = a[n - h:n + h, n - h:n + h]
        a[a == 0] = np.nan
        ax.imshow(a, cmap="gray", vmin=np.nanpercentile(a, 1), vmax=np.nanpercentile(a, 99.8), extent=[-half, half, -half, half], interpolation="none")
        ax.set_xticks([-2, -1, 0, 1, 2])
        ax.set_yticks([-2, -1, 0, 1, 2])
        ax.set_title(f"{letter}  {day}")
        ax.set_xlabel("km east")
    axs[0].set_ylabel("km north")
    style.save(fig, OUT / "fig7_target.png")


ALL = dict(map=fig_map, places=fig_places, dates=fig_dates, time=fig_time, colour=fig_colour, kh9=fig_kh9, target=fig_target)

if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    for k in sys.argv[1:] or ALL:
        ALL[k]()
        print("figure", k)
