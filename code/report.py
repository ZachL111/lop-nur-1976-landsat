"""README.md from the results files, so that no number in it is typed by hand.

    python code/report.py            writes README.md
    python code/report.py check      only compares: exit code 1 if README.md differs from what the results give

The words for every possible outcome were written before the last two blind answers were read."""
import csv
import json
import sys

import mss

R = mss.ROOT / "results"
L = lambda n: json.loads((R / n).read_text())
pct = lambda v: f"{100 * v:.1f} %" if v >= 0.895 or v < 0.10 else f"{100 * v:.0f} %"

HEAD = {
    "CONFIRMED": "The test of 17 November 1976 made the patch, by the rules fixed before the work.",
    "SUPPORTED": "The test of 17 November 1976 probably made the patch, but this is not confirmed.",
    "UNDETERMINED": "The change of the ground is real, but we cannot show that the test made it.",
    "REFUTED": "The change of the ground is real, but the test very probably did not make it.",
    "NO VERDICT": "The change is not in the original files."}

MOVES = {"m": "the chance that such a test leaves a mark that Landsat can see two weeks later",
         "P": "how much the place speaks for the test",
         "w": "how often nature makes such a patch",
         "tests": "how much weight the passed tests get"}


def test7_text(t7):
    parts = t7["parts"]
    if t7["result"] == "PASS" and parts["written records"] == "PASS":
        p = next(p for p in t7["points"] if p["for_1976"] and not p["seismic"])
        return (f"Hui Zhang's book of 2025 gives the target circle of the range for air drops, called G0, as the place of this test. It lies {p['km_from_C']:.1f} km from the centre of the patch, inside it. "
                "This is the point the bomb was aimed at, not a measured burst point. We opened the book, and only in the extracts of a book search, after a first verdict that did not allow a publication. The rule for such records had been on GitHub before (`DECISIONS.md`, point 17).")
    if t7["result"] == "PASS":
        return "The declassified film shows a new burst mark close to the centre of the patch, and it was not there in September 1976."
    if t7["result"] == "FAIL":
        return "The declassified film shows a new burst mark, but it is too far from the patch."
    if t7["result"] == "UNCLEAR":
        return "The parts of the search for the burst point do not give one clear answer (" + "; ".join(f"{k}: {v}" for k, v in parts.items()) + ")."
    return "We found no published position of the burst that does not come from earthquake stations. The small public versions of the declassified film show no burst mark that counts by our rules."


def seismic_text(s):
    r = {x["source"]: x for x in s["rows"] if x["test"] == "1976-11-17"}
    old, gupta, new, others = r["ISC Bulletin as it stood in 1995"], r["Gupta 1995"], r["ISC Bulletin, computed anew"], s["other_air_bursts"]
    ways = ["north", "north-east", "east", "south-east", "south", "south-west", "west", "north-west"]
    way = lambda x: ways[int(((x["direction_seen_from_patch_deg"] + 22.5) % 360) // 45)]
    size = next(x for x in csv.DictReader(open(mss.ROOT / "data/seismic_positions.csv")) if x["source"] == "ISC Bulletin, computed anew")
    assert gupta["patch_in_units_of_the_ellipse"] > 1 and new["patch_in_units_of_the_ellipse"] < 1 and new["G0_in_units_of_the_ellipse"] < 1, "the sentences on the seismic positions need to be written anew"
    assert others["G0_outside_the_ellipse"] == others["count"] == 5
    return (f"They do not agree with each other. The bulletin of 1995 puts the test {old['km_from_patch']:.0f} km {way(old)} of the patch, and Gupta's study of 1995 puts it {gupta['km_from_patch']:.0f} km {way(gupta)}, with a small error area that does not hold the patch. "
            f"The bulletin computed anew puts it {new['km_from_patch']:.0f} km {way(new)}, with an error area of {float(size['half_axis_long_km']):.0f} by {float(size['half_axis_short_km']):.0f} km that holds both the patch and the target. "
            f"The positions of the five other air tests in Gupta's study miss the target by {others['nearest_to_G0_km']:.0f} to {others['farthest_from_G0_km']:.0f} km, each by more than its error area allows.")


def text():
    v, t1, pl, look = L("verdict.json"), L("test1_files.json"), L("place.json"), L("lookalikes.json")
    t7, t8, edge, t6 = L("test7_records.json"), L("test8_kh9.json"), L("kh9_edge.json"), L("test6_blind.json")
    K = t1["collection2"]["as_they_are"]["B5"]["contrast_pct"]
    worst = max(look["groups"].values(), key=lambda x: x["rate"])
    s8 = t8["measure_8b"]
    dates = [a for a in t6["areas"] if a["rank"] == 1][0]
    key = json.loads((mss.ROOT / "review/blind_key.json").read_text())
    look1 = dict(pictures=len(key), days=len({v.split("_")[3] for v in key.values()}))
    pt = {p["label"]: p["km_from_C"] for p in t7["points"]}
    seismic = seismic_text(L("seismic.json"))
    rows = list(csv.reader(open(R / "scorecard.csv")))[1:]
    sun = L("film_sun.json")
    oct_ = next(s["sun_elevation"] for s in mss.scenes() if s["id"][10:25] == "151032_19761027")
    wind = L("weather.json")["windy_days_27_october_to_20_november_1976"]
    assert len(wind) == 1, "the sentence on the windy day needs to be written anew"
    (day, w1), = wind.items()
    windy = (f"And there was a chance for it: between 27 October and 20 November the weather model ERA5 has one windy day, {int(day[8:])} November, "
             f"with {w1['hours_above_10']} hours above 10 m/s and gusts of {w1['strongest_gust_ms']:.0f} m/s. That was five days before the test.")
    assert day == "1976-11-12"
    # the marks that the second and the third blind look are sure of: both in the picture of 11 September 1976, at the target of the drop of 1968
    from pyproj import Transformer
    spots = [(m["east"], m["north"], m["date"]) for m in L("kh9_blind.json")["marks"] if m["counts"]]
    spots += [(mss.C[0] + 1000 * m["east_km"], mss.C[1] + 1000 * m["north_km"], {"300532": "1976/09/11"}.get(m["operation"], m["operation"])) for m in L("kh9_marks.json")["marks"] if m["counts"]]
    assert len(spots) == 2 and all(s[2] == "1976/09/11" for s in spots), "the sentence on the drop target needs to be written anew"
    drop = next(p for p in t7["points"] if p["label"] == "Airburst centre G0")
    dx, dy = Transformer.from_crs(4326, 32645, always_xy=True).transform(drop["lon"], drop["lat"])
    apart = [((x - dx) ** 2 + (y - dy) ** 2) ** 0.5 for x, y, _ in spots]          # metres
    from_C = [((x - mss.C[0]) ** 2 + (y - mss.C[1]) ** 2) ** 0.5 / 1000 for x, y, _ in spots]
    assert max(apart) < 100 and f"{min(from_C):.1f}" == f"{max(from_C):.1f}"
    target = (" Two blind looks, which did not know of each other, found the target itself in the film picture of 11 September 1976: a ring of bright dots with a cross inside, where tracks meet, less than 100 m from the point in the book. "
              "So it was freshly marked two months before the test. The small public versions of the film show no burst mark that counts by our rules.")
    # what if the checks made afterwards had counted: Test 3 (when the ground changed) and Test 8 (three days after) passed
    import verdict
    res = verdict.results()
    better = {**res, "test3": "PASS", "test8": "PASS"}
    w = verdict.rates()
    what_if = [verdict.share(verdict.odds(better, verdict.M[0], verdict.P[0], q)) for q in (w[0], w[2])]
    open_ = v["verdict"] in ("SUPPORTED", "CONFIRMED")
    mpp = sorted(L("kh9_lineup.json")["D3C1212-400951F009"]["metres_per_point"])
    out = f"""# Lop Nur 1976: audit of a possible burst mark in Landsat pictures

**Verdict: {v['verdict']}. {HEAD[v['verdict']]}**

On 17 November 1976 China set off its largest nuclear test, about 4 megatons, in the air over the Lop Nur range. In a Landsat 2 picture of 2 December 1976 a patch of gravel plain there, {L('summary.json')['blind_look']['diameter_km']} to {L('summary.json')['size']['diameter_km']:.0f} km across, is {K:.0f} % brighter than on 27 October. An earlier working package read this as the mark of the test. This repository is the audit of that claim. The rules of each test were on GitHub before its data were opened (`PREDICTIONS.md`).

![The patch in red light before the test, after it, and the change](figures/fig1_patch.png)

## What we found

- **The change is real.** It is in the original files in two versions ({t1['collection2']['as_they_are']['B5']['contrast_pct']:+.2f} and {t1['collection1']['as_they_are']['B5']['contrast_pct']:+.2f} %). On {pl['test2']['n']} other dates the same place changed by {pl['test2']['lowest']:+.1f} to {pl['test2']['highest']:+.1f} %.
- **It is not snow.** The colours fit bright silt, not snow, on both December dates.
- **It was probably there three days after the test.** A declassified KH-9 film picture of 20 November 1976 shows it with {s8['strength']:.2f} of its strength of 2 December, with an error of {s8['error']:.2f}. The highest value at {s8['places']} other places is {s8['highest_at_a_place']:.2f}. The film was taken with the sun {sun['sun_height']:.0f} degrees high, nearly as high as in October ({oct_:.0f}) and much higher than in December (20 to 22), so this is not an old change that only shows at low sun. The ground changed between 27 October and 20 November. Landsat cannot say more, because its pictures of 14 and 15 November are clouded.
- **Someone who did not know put it first.** A blind look at {look1['pictures']} pictures from {look1['days']} days put this patch first of {len(t6['areas'])}, {dates['km_from_C']:.1f} km from the centre in the package, and named only pictures from after the test.
- **But nature does this too.** In the deserts around, {100 * worst['rate']:.1f} % of all places became brighter by at least two thirds as much from one picture to the next at low sun. A window of the size that was searched holds at least one such place in {100 * worst['window_rate']:.0f} % of all cases, and in {100 * L('summary.json')['lookalikes']['window_rate_as_strong']:.0f} % one that changed as much as the patch. {windy}
- **The burst point.** {test7_text(t7)}{target}
- **The seismic positions do not settle the place.** {seismic}

## Scorecard

| Test | Question | Result | Key number | File |
|---|---|---|---|---|
"""
    out += "".join(f"| {a} | {b} | {c} | {d} | `{e}` |\n" for a, b, c, d, e in rows)
    out += f"""
## Probability that the test made the patch

| | |
|---|---|
| Central, by the rule | {pct(v['central'])} |
| Stricter, with every hit of nature counted (Addendum 1) | {pct(v['central_strict'])} |
| Least favourable numbers everywhere | {pct(v['least_favourable'])} |

The verdict needs 90 % in the first two lines. The number that moves the result most is {MOVES[v['moves_most']]}: at its less favourable end the central value is {pct(v['one_number_changed'][v['moves_most']])}. Two of the numbers behind this, the chance that such a test leaves a mark and the weight of the place, are judgements and not measurements.

The film of 20 November was read more closely after its test had been judged (sun height, edge of the film). If this counted as a pass of Tests 3 and 8, the first two lines would be {pct(what_if[0])} and {pct(what_if[1])}. We give this only for information, because it was not in the rules.

"""
    if open_:
        out += "## Publication\n\nThe rule for publishing (`PREDICTIONS.md`, section 5) also asks for a hostile review without an open fatal point and for a check that nobody has published the same finding before. See `REVIEW.md`.\n\n"
    else:
        out += """## Why this is not published

The rule fixed before the work (`PREDICTIONS.md`, section 5) allows it only for SUPPORTED or CONFIRMED. A paper that says "the test made this patch" would claim more than we can show.

"""
    out += f"""## What could settle it

1. **The full scan of the KH-9 frame D3C1212-400951F009** (20 November 1976). We only had the small public version, where one point is about {mpp[0]:.0f} by {mpp[1]:.0f} m on the ground near the patch. The film itself shows details of about one metre. Streaks, burnt ground or things blown over would point to the burst. The US Geological Survey sells such scans on order through EarthExplorer, for about 30 dollars a frame. The centre of the patch lies about {100 * round(10 * L('summary.json')['film']['km_from_centre_to_the_frame'])} m outside this frame. The next frames of the same pass are not in the catalogue. The National Archives of the United States hold the original film.
2. **The full text of two sources.** Hui Zhang, "The Untold Story of China's Nuclear Weapon Development and Testing" (MIT Press, 2025), which we read only in extracts, and chapter 6 of the thesis of Vipin Gupta (Imperial College, 1995, https://spiral.imperial.ac.uk/handle/10044/1/61536), which we could not open. Its table 6.4 lists the Landsat pictures before and after this test, so he may have seen the patch before us.
3. **A sharper measure of how often nature does it,** fixed in advance and tried on new pictures.

## Files

- `paper/paper.pdf`: the paper. `paper/paper.typ` is its source.
- `PREDICTIONS.md`: rules and four addenda, never changed afterwards. The Git history shows when each was pushed.
- `DECISIONS.md`: choices made on the way, with reasons. `REVIEW.md`: what is wrong or weak in the package and in our own work.
- `code/`: every program says at its top what it does and how to start it. `results/`: all results. `figures/`: the pictures.
- `review/`: tasks, answers and keys of the three blind looks. The checksum of each key was pushed before the answer was read.
- `data/`: small exact cut-outs of the originals, and in `data/manifest/` the address, time, size and checksum of every file we fetched. The originals themselves ({L('summary.json')['downloaded_gb']:.1f} GB, all free and without login) are not in the repository. `data/README.md` says where everything comes from and under what terms.

## To repeat it

`./rebuild.sh` works out the results again from the cut-outs, compares them with the ones in `results/`, draws the figures, writes this page and the paper, and checks every number in the paper. It needs Python 3.12 or newer and, the first time, the internet for seven packages. A few results need the full originals. They are taken as they are kept, and the script names them. To make those as well, fetch the originals with `code/fetch.py`, `code/lookalikes.py` and `code/kh9.py`. Each program says at its top how to start it.

## Who did this

Zachary J. Lewis, with Claude, an AI model that wrote the programs, ran the tests and wrote the texts. The three blind looks were done by separate sessions of the same model. No other person has checked this work.
"""
    assert pt, "no points"
    return out


if __name__ == "__main__":
    new = text()
    f = mss.ROOT / "README.md"
    if "check" in sys.argv[1:]:
        same = f.exists() and f.read_text() == new
        print("README.md", "agrees with the results" if same else "DIFFERS from the results")
        sys.exit(0 if same else 1)
    f.write_text(new)
    print("README.md written,", len(new.split()), "words")
