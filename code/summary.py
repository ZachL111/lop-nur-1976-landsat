"""Numbers that the paper and the README need and that no other program writes.   Reads results/ and data/, writes results/summary.json"""
import csv
import datetime as dt
import json

import numpy as np

import mss
import verdict

R = mss.ROOT / "results"
load = lambda n: json.loads((R / f"{n}.json").read_text())
DAY = dt.date(1976, 11, 17)


def main():
    place, t7, t6, look, line, sun, t8, wind = (load(n) for n in ("place", "test7_records", "test6_blind", "lookalikes", "kh9_lineup", "film_sun", "test8_kh9", "weather"))
    scenes, use = mss.scenes(), {x["id"]: x for x in place["scenes"]}
    out = {}

    # the pictures
    corner = [np.array(s["corners"]) for s in scenes]
    lon, lat = 89.7551, 40.8070

    def holds(p):
        """Is the centre of the patch inside the outline of the picture?"""
        inside = False
        for (x1, y1), (x2, y2) in zip(p, np.roll(p, -1, 0)):
            if (y1 > lat) != (y2 > lat) and lon < (x2 - x1) * (lat - y1) / (y2 - y1) + x1:
                inside = not inside
        return inside
    good = [x for x in place["scenes"] if x["usable"]]
    out["pictures"] = dict(all=len(scenes), hold_the_centre=sum(holds(p) for p in corner), usable=len(good), usable_dates=len({x["time"][:10] for x in good}), control_dates=place["test2"]["n"])
    wide = json.loads((mss.ROOT / "data/manifest/wide.json").read_text())
    out["pictures"]["deserts"] = sum(1 for _ in open(mss.ROOT / "data/manifest/wide_files.tsv")) - 1
    out["pictures"]["deserts_listed"] = len(wide)
    rows = list(csv.DictReader(open(mss.ROOT / "data/manifest/downloads.tsv"), delimiter="\t"))
    wide_bytes = sum(int(r["bytes"]) for r in csv.DictReader(open(mss.ROOT / "data/manifest/wide_files.tsv"), delimiter="\t"))
    out["downloaded_gb"] = (sum(int(r["bytes"]) for r in rows if (r["bytes"] or "").isdigit()) + wide_bytes) / 1e9

    # the patch, date by date: of several pictures of one date the one that shows most of it
    dates = {}
    for x in place["scenes"]:
        d = x["time"][:10]
        if x["usable"] and x.get("contrast_pct") is not None and (d not in dates or x["seen"] > dates[d]["seen"]):
            dates[d] = dict(contrast_pct=x["contrast_pct"], strength=x.get("strength"), error=x.get("strength_error"), seen=x["seen"], sun=x["sun"], days_after_the_test=(dt.date.fromisoformat(d) - DAY).days)
    first, second = (next(s for s in scenes if s["id"][10:25] == k) for k in ("151032_19761027", "151032_19761202"))
    out["dates"] = {k: dates[k] for k in ("1976-12-02", "1976-12-21", "1977-02-13", "1977-03-02", "1977-03-03", "1977-03-20", "1977-04-07", "1977-04-26", "1977-05-31", "1973-06-12", "1973-06-30")}
    out["days"] = {"october_picture_before": (DAY - dt.date(1976, 10, 27)).days, "film_after": (dt.date(1976, 11, 20) - DAY).days, "december_picture_after": (dt.date(1976, 12, 2) - DAY).days, "between": (dt.date(1976, 12, 2) - dt.date(1976, 10, 27)).days}
    out["sun"] = dict(october=first["sun_elevation"], december=second["sun_elevation"], late_december=dates["1976-12-21"]["sun"], film=sun["sun_height"])
    late = {x["time"][:10]: x for x in place["scenes"] if x["time"] >= "1978-11" and x["usable"] and x.get("strength") is not None and np.isfinite(x["strength"])}
    out["late_1978"] = {d: dict(day=int(d[8:]), strength=x["strength"], error=x["strength_error"], clear_share=x["clear_within_12km"], sun=x["sun"]) for d, x in late.items()}

    # how large the patch is on 2 December, from the change map smoothed over about 1 km
    from scipy import ndimage as ndi
    import place as place_code
    ref, dec = place_code.load(place_code.REF), place_code.load(place_code.DEC2)
    r = mss.distance(ref.shape)
    d, k = mss.change(dec, ref, r)[0], 1000 / place_code.PX
    ok = np.isfinite(d)
    smooth = ndi.gaussian_filter(np.where(ok, d, 0), k) / np.maximum(ndi.gaussian_filter(ok.astype(float), k), 1e-3)
    top, base = smooth[r < 6].mean(), smooth[(r > 18) & (r < 22)].mean()
    label, _ = ndi.label(smooth > (top + base) / 2)
    at = np.unravel_index(np.argmin(r), r.shape)
    area = float((label == label[at]).sum() * (place_code.PX / 1000) ** 2)
    x, y = mss.axes(ref.shape)
    inside = label == label[at]
    out["size"] = dict(area_km2=area, diameter_km=float(2 * np.sqrt(area / np.pi)), centre_km_from_C=float(np.hypot(x[inside].mean() - mss.C[0], y[inside].mean() - mss.C[1]) / 1000), middle_pct=float(100 * (top - base) / np.nanmean(ref[r < 10])))

    # places
    from pyproj import Transformer
    to = Transformer.from_crs(4326, 32645, always_xy=True)
    pts = {p["label"]: np.array(to.transform(p["lon"], p["lat"])) for p in t7["points"]}
    names = {"G0": "Airburst centre G0", "GZ2": "GZ-2, air drop marker, 1970", "first_test": "First test, 1964", "test_1973": "Test of 27 June 1973", "bulletin": "Seismic, bulletin", "gupta": "Seismic, Gupta 1995"}
    xy = {k: pts[v] for k, v in names.items()}
    km = lambda a, b: float(np.hypot(*(np.array(a) - np.array(b))) / 1000)
    out["km_from_centre"] = {k: km(v, mss.C) for k, v in xy.items()}
    out["km_from_G0"] = {k: km(v, xy["G0"]) for k, v in xy.items() if k != "G0"}
    a, b, az = next(p["ellipse_95"] for p in t7["points"] if "ellipse_95" in p)

    def in_ellipse(p):
        """1 is the edge of Gupta's 95 % ellipse."""
        d, t = (np.array(p) - xy["gupta"]) / 1000, np.radians(az)
        along, across = d[0] * np.sin(t) + d[1] * np.cos(t), d[0] * np.cos(t) - d[1] * np.sin(t)
        return float(np.hypot(along / a, across / b))
    out["gupta_ellipse"] = dict(edge_is_1=True, centre_of_the_patch=in_ellipse(mss.C), G0=in_ellipse(xy["G0"]))
    marks = [(m["east"], m["north"]) for m in load("kh9_blind")["marks"] if m["counts"]] + [(mss.C[0] + 1000 * m["east_km"], mss.C[1] + 1000 * m["north_km"]) for m in load("kh9_marks")["marks"] if m["counts"]]
    out["target_in_the_film"] = dict(marks=len(marks), metres_from_G0=[1000 * km(m, xy["G0"]) for m in marks], certainty=[m["certainty_percent"] for f in ("kh9_blind", "kh9_marks") for m in load(f)["marks"] if m["counts"]])
    # how much would the place say if a natural patch could lie anywhere in the window with the same chance?
    x, y = mss.axes((750, 800))
    r = np.hypot(x - xy["G0"][0], y - xy["G0"][1]) / 1000
    out["share_of_window_within_8_km_of_G0"] = float((r <= 8).mean())
    out["factor_from_the_area"] = float(1 / (r <= 8).mean())
    out["factor_in_the_rules"] = verdict.P[0] * verdict.NUMBERS["test7"]["PASS"]
    # the same if it can only lie on ground as even as Test 5 demands (16 %), or nearly as even as the patch itself (12 %)
    z = np.load(mss.KEPT / "even_ground.npz")
    e, n = np.meshgrid(z["east"], z["north"])
    near = np.hypot(e - xy["G0"][0], n - xy["G0"][1]) <= 8000
    out["even_ground"] = dict(spread_at_the_centre_pct=float(z["spread_pct"][e.shape[0] // 2, e.shape[1] // 2]), factor={str(k): float((z["spread_pct"] <= k).sum() / ((z["spread_pct"] <= k) & near).sum()) for k in (16, 12)})

    # the odds without the book, and with the checks made afterwards counted as passes
    res, w = verdict.results(), verdict.rates()
    def three(q):
        return dict(central=verdict.share(verdict.odds(q, verdict.M[0], verdict.P[0], w[0])), strict=verdict.share(verdict.odds(q, verdict.M[0], verdict.P[0], w[2])), least=verdict.share(verdict.odds(q, verdict.M[1], verdict.P[1], w[1], True)))
    number = load("test7_records")["number"]
    without = {}
    for name, factor in (("without_the_book", number), ):
        for k, v in dict(central=verdict.odds(res, verdict.M[0], verdict.P[0], w[0]) / factor, strict=verdict.odds(res, verdict.M[0], verdict.P[0], w[2]) / factor, least=verdict.odds(res, verdict.M[1], verdict.P[1], w[1], True) / np.sqrt(factor)).items():
            without[k] = float(verdict.share(v))
    without["verdict"] = verdict.scale({**res, "test7": "NO DATA"}, without["central"], without["least"], without["strict"])
    out["without_the_book"] = without
    out["if_test_8_had_passed"] = three({**res, "test8": "PASS"})        # Addendum 3 allows to say this for information
    out["strict_one_number_changed"] = {"m": verdict.share(verdict.odds(res, verdict.M[1], verdict.P[0], w[2])), "P": verdict.share(verdict.odds(res, verdict.M[0], verdict.P[1], w[2])), "tests": verdict.share(verdict.odds(res, verdict.M[0], verdict.P[0], w[2], True))}
    out["odds"] = dict(central=verdict.odds(res, verdict.M[0], verdict.P[0], w[0]), strict=verdict.odds(res, verdict.M[0], verdict.P[0], w[2]))
    out["even_ground"]["probability_with_the_smaller_factor"] = {k: verdict.share(v * out["even_ground"]["factor"]["12"] / out["factor_in_the_rules"]) for k, v in out["odds"].items()}
    out["tests"] = len(res)
    out["passed"] = sum(v == "PASS" for v in res.values())
    out["unclear"] = sum(v == "UNCLEAR" for v in res.values())

    # the blind look
    first_area = next(q for q in t6["areas"] if q["rank"] == 1)
    out["blind_look"] = dict(pictures=len(json.loads((mss.ROOT / "review/blind_key.json").read_text())), areas=len(t6["areas"]), km_from_centre=first_area["km_from_C"], diameter_km=first_area["diameter_km"], dates=len(first_area["dates"]), dates_before_the_test=sum(d < "19761117" for d in first_area["dates"]))

    # look-alikes: the group with the higher rate, as in the rule
    low = max(look["groups"].values(), key=lambda q: q["rate"])
    out["lookalikes"] = {k: low[k] for k in ("pairs", "trials", "hits", "darker_hits", "rate", "rate_upper95", "windows", "windows_with_hit", "windows_with_lasting_hit", "window_rate", "window_lasting_rate", "window_rate_upper95")}
    # not part of the rule: rises as strong as the one at the patch itself, by the measure of Test 5
    limit = float(look["real_case"][0]["k"])
    trials = [r for r in csv.DictReader(open(R / "lookalikes_trials.csv")) if r["state"] == "trial" and r["real"] == "False" and float(r["sun_second"]) < 30]
    by_window = {}
    for r in trials:
        by_window.setdefault((r["first"], r["second"], r["window"]), []).append(float(r["k"]))
    full = [v for v in by_window.values() if len(v) >= 10]
    assert (len(trials), len(full)) == (low["trials"], low["windows"])
    out["lookalikes"].update(rise_at_the_patch_pct=limit, as_strong=sum(float(r["k"]) >= limit for r in trials), as_strong_rate=float(np.mean([float(r["k"]) >= limit for r in trials])),
                             windows_with_one_as_strong=sum(max(v) >= limit for v in full), window_rate_as_strong=float(np.mean([max(v) >= limit for v in full])))

    # the film of 20 November
    nov = line["D3C1212-400951F009"]
    s8 = t8["measure_8b"]
    out["film"] = dict(metres_per_point=sorted(nov["metres_per_point"]), rms_m=nov["rms_m"], inner_circle_seen=t8["inner_circle_seen"], strength=s8["strength"], error=s8["error"], in_errors=s8["strength"] / s8["error"], highest_elsewhere=s8["highest_at_a_place"], places=s8["places"])
    import kh9
    n = "D3C1212-400951F009"
    cam = kh9.Camera(kh9.frames()[n], kh9.size(n), nov["correction"])
    out["film"]["km_from_centre_to_the_frame"] = min(km(kh9.ground(cam, c, nov["edges"][3]), mss.C) for c in np.arange(nov["centre_column_row"][0] - 30, nov["centre_column_row"][0] + 31, 5.0))

    days = wind["windy_days_27_october_to_20_november_1976"]
    out["windy_days"] = dict(count=len(days), hours=[d["hours_above_10"] for d in days.values()], gust_ms=[d["strongest_gust_ms"] for d in days.values()], days_before_the_test=[(DAY - dt.date.fromisoformat(d)).days for d in days])
    w = wind["strongest_wind_2_december_to_13_february"]
    assert all(d.startswith("1976-12-") for d in w["days_above_10"])
    out["strongest_later_wind"] = dict(ms=w["wind_ms"], days_of_december=[int(d[8:]) for d in w["days_above_10"]])
    # added for the points of the two hostile reviews, after the verdict; nothing of it changes the verdict
    def strict(m=verdict.M[0], p=verdict.P[0], rate=verdict.rates()[2], factor=1.0):
        """The stricter count with one thing changed."""
        return verdict.share(verdict.odds(res, m, p, rate) * factor)
    targets, table = load("targets"), verdict.NUMBERS
    free, near = targets["windows"]["net_of_2_km"]["rate"], out["even_ground"]["factor"]["12"] / out["factor_in_the_rules"]
    measured, measured_low = ([q[k] for q in targets["probability"].values()] for k in ("m_central", "m_low"))
    windows = {}
    for r in trials:                       # of the windows with a rise: could it be seen again, and was it still there?
        windows.setdefault((r["first"], r["second"], r["window"]), []).append((float(r["k"]) >= look["hit_pct"], r["lasting"]))
    hit = [[last for h, last in v if h] for v in windows.values() if len(v) >= 10 and any(h for h, _ in v)]
    judged = [v for v in hit if any(last != "no later picture" for last in v)]
    lasting = sum("yes" in v for v in judged)
    low_q = max(look["groups"].values(), key=lambda q: q["rate"])
    assert (len(hit), lasting) == (low_q["windows_with_hit"], low_q["windows_with_lasting_hit"])
    w_judged = out["lookalikes"]["window_rate"] * lasting / len(judged)
    out["other_choices"] = dict(limit_of_the_odds=9.0, m_half=strict(m=verdict.M[0] / 2), test4_counted_1=strict(factor=1 / table["test4"]["PASS"]), test7_counted_5=strict(factor=5 / number), test7_counted_2=strict(factor=2 / number),
                                free_centre=strict(rate=free), free_centre_and_smaller_factor=strict(rate=free, factor=near), measured_lowest=min(measured), measured_highest=max(measured), measured_low_m_lowest=min(measured_low), measured_low_m_highest=max(measured_low),
                                hits_not_judged=low_q["hits_without_later_picture"], hits_judged=low_q["hits"] - low_q["hits_without_later_picture"], hits_lasting=low_q["lasting"], windows_judged=len(judged), windows_lasting=lasting, w_from_the_judged_windows=w_judged,
                                by_the_rule_with_the_judged_windows=verdict.share(verdict.odds(res, verdict.M[0], verdict.P[0], w_judged)), the_same_without_the_book=verdict.share(verdict.odds(res, verdict.M[0], verdict.P[0], w_judged) / number))
    # the control dates with a low sun, by the strength (one picture for each date, at least a tenth of the ground clear)
    best = {}
    for x in place["scenes"]:
        d = x["time"][:10]
        if x["group"] == "control" and x["usable"] and x.get("strength") is not None and np.isfinite(x["strength"]) and x["clear_within_12km"] >= 0.1 and (d not in best or x["clear_within_12km"] > best[d]["clear_within_12km"]):
            best[d] = x
    v = {k: [x["strength"] for x in best.values() if (x["sun"] < 30) == q] for k, q in (("low", True), ("high", False))}
    out["control_strength"] = {k: dict(dates=len(q), mean=float(np.mean(q)), lowest=min(q), highest=max(q)) for k, q in v.items()}
    q = [x["contrast_pct"] for x in best.values() if x["sun"] < 30]
    out["control_strength"]["low"]["contrast_pct"] = dict(lowest=min(q), mean=float(np.mean(q)), highest=max(q))
    # the other areas that the blind look named
    answer = {a["rank"]: a for a in json.loads((mss.ROOT / "review/blind_answer.json").read_text())["areas"]}
    out["blind_look"]["other_areas"] = {str(a["rank"]): dict(km_from_C=a["km_from_C"], diameter_km=a["diameter_km"], change_pct=answer[a["rank"]]["strength_percent"], sign=answer[a["rank"]]["sign"], kind=answer[a["rank"]]["kind"], dates=a["dates"]) for a in t6["areas"] if a["rank"] > 1}
    # the checks after the reviews, in the form in which the text gives them
    after, blocks = load("after"), s8["on_blocks_of_1_km"]
    c = list(after["centre"].values())
    ends = lambda v: [min(v), max(v)]
    out["centre"] = dict(km_from_the_target=ends([q["km_from_the_target"] for q in c]), km_from_C=ends([q["km_from_C"] for q in c]), error_km=ends([e for q in c for e in q["centre_error_km"]]), radius_km=ends([q["radius_km"] for q in c]), explains=ends([q["explains"] for q in c]))
    steps = {}
    for x in after["small_disc"]["dates"]:
        steps.setdefault(x["date"], []).append(x["step_pct"])
    out["small_disc"] = dict(steps_pct={k: ends(v) for k, v in steps.items()}, other_places=ends([x["places"] for x in after["small_disc"]["dates"] if x["date"] == "1976-10-10"]), as_high_on_10_october=sum(x["higher"] for x in after["small_disc"]["dates"] if x["date"] == "1976-10-10"))
    out["film"].update(on_blocks=dict(strength=blocks["3"]["strength"], error=blocks["3"]["error"], in_errors=blocks["3"]["strength"] / blocks["3"]["error"]), on_blocks_range=ends([q["strength"] for q in blocks.values()]))
    held = {k: q for k, q in after["late_1978"]["dates"].items()}
    out["late_1978_of_test_3c"] = {k: dict(strength=q["strength"], error=q["error"], in_the_picture=q["ground_in_the_picture"], clear=q["clear_share"]) for k, q in held.items()}
    on = after["late_1978"]["on_the_ground_of_22_november_1978"]
    out["on_the_ground_of_22_november_1978"] = dict(late_1978=ends([q["strength"] for k, q in on.items() if k[:4] == "1978"]), january_1973=ends([q["strength"] for k, q in on.items() if k[:7] == "1973-01"]),
                                                   before_the_test_at_higher_sun=ends([q["strength"] for k, q in on.items() if k < "1976-11-17" and q["sun"] > 30]))
    (R / "summary.json").write_text(json.dumps(out, indent=1))
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
