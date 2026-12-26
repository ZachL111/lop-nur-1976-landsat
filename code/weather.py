"""The weather between the pictures: ERA5 at the patch (through the Open-Meteo archive; snow on the ground from the ARCO copy, code/fetch_snow.py) and the daily reports of stations around it (NOAA GSOD, and for rain and snow the two nearest gauges in NOAA GHCN-Daily).   Writes results/weather.json"""
import csv
import json

import numpy as np

import mss

OUT = mss.ROOT / "results/weather.json"
SPANS = {"27 Oct to 2 Dec 1976": ("1976-10-27", "1976-12-02"), "17 Nov to 2 Dec 1976": ("1976-11-17", "1976-12-02"), "2 to 21 Dec 1976": ("1976-12-02", "1976-12-21"), "21 Dec 1976 to 7 Apr 1977": ("1976-12-21", "1977-04-07"),
         "7 Apr to 31 May 1977": ("1977-04-07", "1977-05-31")}


def stations():
    """The daily reports, station by station: from the original files, or from the columns and months kept in the repository."""
    first = sorted((mss.EXT / "weather").glob("gsod_1976_*.csv"))
    if first:
        return {p.stem[-5:]: [r for y in ("1976", "1977") for r in csv.DictReader(open(p.parent / p.name.replace("1976", y)))] for p in first}
    out = {}
    for r in csv.DictReader(open(mss.KEPT / "weather/stations.csv")):
        out.setdefault(r["STATION"], []).append(r)
    return out


def wind_between():
    """The main measure on successive dates of Test 2 and the dates after the test, and the wind of the model between them (October 1972 to July 1973 and October 1976 to May 1977)."""
    best = {}
    for x in json.loads((mss.ROOT / "results/place.json").read_text())["scenes"]:
        if x["usable"] and x.get("contrast_pct") is not None and (x["time"][:10] not in best or x["seen"] > best[x["time"][:10]]["seen"]):
            best[x["time"][:10]] = x
    best["1976-10-27"] = dict(contrast_pct=0.0)                          # the reference picture itself
    pairs = []
    for name in ("era5_1972.json", "era5_1976.json"):
        h = json.loads(mss.weather(name).read_text())["hourly"]
        t, v = np.array(h["time"], "datetime64[m]"), np.array([np.nan if q is None else q for q in h["wind_speed_10m"]], float)
        days = [d for d in sorted(best) if t[0] <= np.datetime64(d + "T04:00") <= t[-1]]
        for a, b in zip(days[:-1], days[1:]):
            if (np.datetime64(b) - np.datetime64(a)).astype(int) > 1:                # the same place is seen again on the next day from the next path
                k = (t >= np.datetime64(a + "T04:00")) & (t < np.datetime64(b + "T04:00"))
                pairs.append(dict(first=a, second=b, change_pct=best[b]["contrast_pct"] - best[a]["contrast_pct"], hours_above_10=int((v[k] > 10).sum()), strongest_ms=float(np.nanmax(v[k]))))
    test = next(p for p in pairs if p["first"] < "1976-11-17" <= p["second"])
    other = [p for p in pairs if p is not test]
    return dict(pairs=pairs, with_the_test_between=test, others=len(other), highest_rise_pct=max(p["change_pct"] for p in other), others_with_more_wind=sum(p["hours_above_10"] > test["hours_above_10"] for p in other),
                most_hours=max(p["hours_above_10"] for p in other), strongest_ms=max(p["strongest_ms"] for p in other))


def main():
    j = json.loads(mss.weather("era5_1976.json").read_text())
    h = {k: np.array([np.nan if v is None else v for v in x], float) for k, x in j["hourly"].items() if k != "time"}
    t = np.array(j["hourly"]["time"], "datetime64[m]")
    res = dict(grid_point=[j["latitude"], j["longitude"], j["elevation"]], era5={}, stations={})
    snow = {r["day_04utc"]: r for r in csv.DictReader(open(mss.ROOT / "data/derived/era5_snow_1976.csv"))}
    res["snow_on_the_ground_mm_water"] = {d: [float(snow[d][k]) for k in ("snow_mm_water_at_40.75N_89.75E", "lowest_of_9_points", "highest_of_9_points")] for d in ("1976-10-27", "1976-10-28", "1976-11-07", "1976-11-09", "1976-11-14", "1976-11-17", "1976-12-02", "1976-12-21", "1977-02-13", "1977-03-02", "1977-03-20", "1977-04-07")}
    for name, (a, b) in SPANS.items():
        k = (t >= np.datetime64(a + "T04:00")) & (t < np.datetime64(b + "T04:00"))
        res["era5"][name] = dict(water_mm=float(np.nansum(h["precipitation"][k])), snowfall_cm=float(np.nansum(h["snowfall"][k])), hours=int(k.sum()),
                                 temperature_c=[float(np.nanmin(h["temperature_2m"][k])), float(np.nanmean(h["temperature_2m"][k])), float(np.nanmax(h["temperature_2m"][k]))],
                                 strongest_wind_ms=float(np.nanmax(h["wind_speed_10m"][k])), strongest_gust_ms=float(np.nanmax(h["wind_gusts_10m"][k])), hours_wind_above_10=int((h["wind_speed_10m"][k] > 10).sum()),
                                 mean_wind_from_deg=float(np.degrees(np.arctan2(np.nanmean(np.sin(np.radians(h["wind_direction_10m"][k])) * h["wind_speed_10m"][k]), np.nanmean(np.cos(np.radians(h["wind_direction_10m"][k])) * h["wind_speed_10m"][k]))) % 360))
    for day in ("1976-10-27", "1976-10-28", "1976-12-02", "1976-12-21", "1977-02-13", "1977-03-02", "1977-04-07"):
        k = t == np.datetime64(day + "T04:00")
        res["era5"].setdefault("at_the_pictures", {})[day] = dict(temperature_c=float(h["temperature_2m"][k][0]), wind_ms=float(h["wind_speed_10m"][k][0]), cloud_pct=float(h["cloud_cover"][k][0]))
    c = np.array([732394.0, 4520991.0])
    from pyproj import Transformer
    tr = Transformer.from_crs("EPSG:4326", "EPSG:32645", always_xy=True)
    for number, rows in stations().items():
        s = rows[0]
        x, y = tr.transform(float(s["LONGITUDE"]), float(s["LATITUDE"]))
        out = dict(name=s["NAME"], lat=float(s["LATITUDE"]), lon=float(s["LONGITUDE"]), km=float(np.hypot(x - c[0], y - c[1]) / 1000), spans={})
        for name, (a, b) in SPANS.items():
            d = [r for r in rows if a <= r["DATE"] < b]
            num = lambda k, bad: [float(r[k]) for r in d if float(r[k]) < bad]
            pr = num("PRCP", 99)
            out["spans"][name] = dict(days=len(d), days_with_snow_or_hail_reported=sum(r["FRSHTT"].zfill(6)[2] == "1" for r in d), days_with_rain_reported=sum(r["FRSHTT"].zfill(6)[1] == "1" for r in d), water_mm=round(25.4 * sum(pr), 1), days_with_water_value=len(pr),
                                      snow_depth_days=len(num("SNDP", 999)), highest_mean_wind_ms=round(0.5144 * max(num("MXSPD", 999) or [float("nan")]), 1), mean_temperature_c=round((np.mean(num("TEMP", 9999) or [np.nan]) - 32) / 1.8, 1))
        res["stations"][number] = out
    # added after Test 8: the windy days between the last picture without the patch (27 October) and the film of 20 November
    h = j["hourly"]
    days = {}
    for when, v, g in zip(h["time"], h["wind_speed_10m"], h["wind_gusts_10m"]):
        if "1976-10-27" <= when[:10] <= "1976-11-20" and v > 10:
            d = days.setdefault(when[:10], dict(hours_above_10=0, strongest_wind_ms=0.0, strongest_gust_ms=0.0))
            d.update(hours_above_10=d["hours_above_10"] + 1, strongest_wind_ms=max(d["strongest_wind_ms"], v), strongest_gust_ms=max(d["strongest_gust_ms"], g))
    res["windy_days_27_october_to_20_november_1976"] = days
    # added while the paper was written: the strongest wind after the pictures of December, and what the two nearest rain gauges had
    later = [(v, g, w, when) for when, v, g, w in zip(h["time"], h["wind_speed_10m"], h["wind_gusts_10m"], h["wind_direction_10m"]) if "1976-12-02T04" <= when < "1977-02-13T04"]
    top = max(later)
    res["strongest_wind_2_december_to_13_february"] = dict(when=top[3], wind_ms=top[0], from_deg=top[2], days_above_10=sorted({x[3][:10] for x in later if x[0] > 10}))
    res["rain_gauges_27_october_to_21_december_1976"] = {}
    for number, name in (("CHM00051765", "Tikanlik"), ("CHM00051777", "Ruoqiang")):
        d = [r for r in csv.DictReader(open(mss.KEPT / "weather/rain_gauges.csv")) if r["STATION"] == number and "1976-10-27" <= r["DATE"] <= "1976-12-21"]
        x, y = tr.transform(float(d[0]["LONGITUDE"]), float(d[0]["LATITUDE"]))
        res["rain_gauges_27_october_to_21_december_1976"][name] = dict(km=float(np.hypot(x - c[0], y - c[1]) / 1000), days=len(d), days_with_a_value=sum(r["PRCP_tenths_mm"] != "" for r in d), water_mm=sum(float(r["PRCP_tenths_mm"] or 0) for r in d) / 10)
    # added for the hostile reviews: what the stations around say about the wind of 27 October to 20 November, on which days the model has snow on the ground,
    # and whether the wind between other pictures of the same place ever made it brighter
    windy = {}
    for number, rows in stations().items():
        for r in rows:
            if "1976-10-27" <= r["DATE"] <= "1976-11-20" and float(r["MXSPD"]) < 900 and 0.5144 * float(r["MXSPD"]) > 10:
                windy.setdefault(r["DATE"], []).append(number)
    res["stations_above_10_ms_27_october_to_20_november_1976"] = dict(days_at_one_or_more=len(windy), days_at_two_or_more=sum(len(v) > 1 for v in windy.values()), stations=len(res["stations"]),
                                                                       km=[min(res["stations"][n]["km"] for v in windy.values() for n in v), max(res["stations"][n]["km"] for v in windy.values() for n in v)], by_day=dict(sorted(windy.items())))
    lying = [d for d in sorted(snow) if float(snow[d]["snow_mm_water_at_40.75N_89.75E"]) > 0.05]
    runs = []
    for d in lying:
        if runs and (np.datetime64(d) - np.datetime64(runs[-1][1])).astype(int) == 1:
            runs[-1][1] = d
        else:
            runs.append([d, d])
    longest = max(runs, key=lambda q: (np.datetime64(q[1]) - np.datetime64(q[0])).astype(int))
    warm = [v for when, v in zip(h["time"], h["temperature_2m"]) if "1976-10-28" <= when[:10] <= "1976-12-21"]
    res["model_snow_on_the_ground"] = dict(first_day=min(snow), last_day=max(snow), spells=runs, longest=longest, days_of_the_longest=int((np.datetime64(longest[1]) - np.datetime64(longest[0])).astype(int)) + 1,
                                           water_mm={d: float(snow[d]["snow_mm_water_at_40.75N_89.75E"]) for d in ("1976-10-27", "1976-11-20", "1976-12-02", "1976-12-21", "1977-02-13", "1977-03-02", "1977-04-07")},
                                           temperature_28_october_to_21_december_c=[min(warm), float(np.mean(warm)), max(warm)])
    res["wind_between_other_pictures"] = wind_between()
    OUT.write_text(json.dumps(res, indent=1))
    for n, x in res["era5"].items():
        print(n, x)
    for s, x in sorted(res["stations"].items(), key=lambda q: q[1]["km"]):
        print(s, x["name"], f"{x['km']:.0f} km"); [print("     ", n, y) for n, y in list(x["spans"].items())[:4]]


if __name__ == "__main__":
    main()
