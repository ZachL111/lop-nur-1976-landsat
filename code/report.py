"""README.md from the results files, so that no computed number in it is typed by hand.

    python code/report.py            writes README.md
    python code/report.py check      only compares: exit code 1 if README.md differs from what the results give

The first lines for every possible verdict were written before the last two blind answers were read. The sentences below them belong to the
results as they are: where a result changes its sign or its class, the program stops, so that the sentence is written anew."""
import csv
import json
import sys

import mss

R = mss.ROOT / "results"
L = lambda n: json.loads((R / f"{n}.json").read_text())
one = lambda v: f"{100 * v:.1f} %"
whole = lambda v: f"{100 * v:.0f} %"

HEAD = {
    "CONFIRMED": "The test of 17 November 1976 made the patch, by the rules fixed before the work.",
    "SUPPORTED": "The test of 17 November 1976 probably made the patch, but this is not confirmed.",
    "UNDETERMINED": "The change of the ground is real, but we cannot show that the test made it.",
    "REFUTED": "The change of the ground is real, but the test very probably did not make it.",
    "NO VERDICT": "The change is not in the original files."}


def seismic_text(s):
    r = {x["source"]: x for x in s["rows"] if x["test"] == "1976-11-17"}
    gupta, new, old, british = r["Gupta 1995"], r["ISC Bulletin, computed anew"], r["ISC Bulletin as it stood in 1995"], r["British study (AWE)"]
    others = s["other_air_bursts"]
    ways = ["north", "north-east", "east", "south-east", "south", "south-west", "west", "north-west"]
    way = lambda x: ways[int(((x["direction_seen_from_patch_deg"] + 22.5) % 360) // 45)]
    size = next(x for x in csv.DictReader(open(mss.ROOT / "data/seismic_positions.csv")) if x["source"] == "ISC Bulletin, computed anew")
    assert gupta["patch_in_units_of_the_ellipse"] > 1 and new["patch_in_units_of_the_ellipse"] < 1 and new["G0_in_units_of_the_ellipse"] < 1, "the sentences on the seismic positions need to be written anew"
    assert others["G0_outside_the_ellipse"] == others["count"] == 5
    long_, short = (2 * float(size[f"half_axis_{k}_km"]) for k in ("long", "short"))
    return (f"Gupta's study of 1995 puts the test {gupta['km_from_patch']:.0f} km {way(gupta)} of the patch, with a small error area that holds neither the patch nor the target. "
            f"The International Seismological Centre lists this position as a reference, good to 5 km. If that is right, the bomb did not burst at the target. "
            f"But the other solutions disagree with it: {old['km_from_patch']:.0f} km {way(old)} (bulletin of 1995), {british['km_from_patch']:.0f} km {way(british)} (a British study) and {new['km_from_patch']:.0f} km {way(new)} (the bulletin computed anew). "
            f"The 90 % error area of the last one, about {long_:.0f} by {short:.0f} km, holds both the patch and the target. "
            f"In Gupta's study five other air tests miss the target by {others['nearest_to_G0_km']:.0f} to {others['farthest_from_G0_km']:.0f} km, each by more than its error area allows.")


def text():
    v, s, t1, pl, t7, w, after = L("verdict"), L("summary"), L("test1_files"), L("place"), L("test7_records"), L("weather"), L("after")
    o, look, film, blind, book = s["other_choices"], s["lookalikes"], s["film"], s["blind_look"], s["without_the_book"]
    snow, wind, other_wind, high = w["model_snow_on_the_ground"], s["windy_days"], w["wind_between_other_pictures"], after["plain"]["highest"]
    t3c = s["late_1978_of_test_3c"]
    rows = list(csv.reader(open(R / "scorecard.csv")))[1:]
    assert v["verdict"] == "SUPPORTED" and book["verdict"] == "UNDETERMINED" and t7["parts"]["written records"] == "PASS", "the sentences on the verdict need to be written anew"
    assert wind["count"] == 1 and wind["days_before_the_test"] == [5] and blind["dates_before_the_test"] == 0 and snow["days_of_the_longest"] == 101
    assert v["moves_most"] == "P" and other_wind["highest_rise_pct"] < 6.2 and 0.7 < film["on_blocks"]["strength"] < 1.3
    assert max(s["target_in_the_film"]["metres_from_G0"]) < 100 and high["first"] == "1977-04-07" and high["second"] == "1977-05-31"
    old, new = (t1[k]["as_they_are"]["B5"]["contrast_pct"] for k in ("collection1", "collection2"))
    points = film["metres_per_point"]
    out = f"""# Lop Nur 1976: audit of a possible burst mark in Landsat pictures

**Verdict: {v['verdict']}. {HEAD[v['verdict']]}**

Our probability is about {whole(v['central_strict'])}, by the stricter of two counts. Another count, made after the verdict, gives {100 * o['measured_lowest']:.0f} to {whole(o['measured_highest'])}. With the least favourable numbers it is {whole(v['least_favourable'])}.

On 17 November 1976 China made its largest nuclear test, about 4 megatons, in the air over its range near Lop Nur. In a Landsat 2 picture of 2 December 1976 a round patch of gravel plain there, {blind['diameter_km']} to {s['size']['diameter_km']:.0f} km across, is {new:.0f} % brighter than on 27 October. An earlier session of the AI system Claude took this for the mark of the test. This repository is the check of that claim, with eight tests.

The verdict hangs on one line of a book that we could read only in search extracts. Without the book it is UNDETERMINED ({whole(book['strict'])}).

![The patch in red light before the test, after it, and the change](figures/fig1_patch.png)

## What we found

- **The change is real.** It is in the original files in two versions ({new:+.2f} and {old:+.2f} %). On {pl['test2']['n']} other dates the same place changed by {pl['test2']['lowest']:+.1f} to {pl['test2']['highest']:+.1f} %.
- **Its colours fit bright silt, not snow.** But a weather model has a thin snow cover on the plain from 8 November to 16 February, so a small doubt remains.
- **It was probably there three days after the test.** An American spy satellite photographed half of the place on 20 November 1976. By our rules this test is UNCLEAR. A second measure, which may count only against the claim, gives {film['on_blocks']['strength']:.2f} ± {film['on_blocks']['error']:.2f} of the strength of 2 December ({film['strength']:.2f} ± {film['error']:.2f} before a reviewer found that it had not been measured like the other dates). The sun stood {s['sun']['film']:.0f} degrees high, nearly as high as in October ({s['sun']['october']:.0f}), so the patch is not an old mark that shows only at low sun. The ground probably changed between 27 October and 20 November.
- **A blind look put it first, but it was not fully blind.** A fresh session of the same AI model got {blind['pictures']} pictures from {s['pictures']['usable_dates']} days without dates. It put this patch first of {blind['areas']}, and named only dates after the test. It had seen the name of the place by accident. By our rule the result is UNCLEAR.
- **Nature does this too.** In the deserts around, {one(look['rate'])} of all places became brighter by at least two thirds as much from one picture to the next at low sun. A window of the size that was searched holds such a place in {whole(look['window_rate'])} of all cases, and one that changed as much as the patch in {whole(look['window_rate_as_strong'])}. On the same plain, {high['km_from_C']:.0f} km away, the ground brightened by {high['pct']:.1f} % in the spring of 1977, without a test. And there was a chance for it: in the weather model a windy day falls on 12 November, five days before the test. But stronger wind left no such patch at other times.
- **The place fits, and this decides the verdict.** Hui Zhang's book of 2025 gives the range's target for air drops as the place of this test. The target lies inside the patch, about {s['km_from_centre']['G0']:.0f} km from its centre. This was hardly a risk for the claim: we knew already that the target lies inside the patch. What we did not know was whether this bomb was aimed there. The target is not a measured burst point. We opened the book after a first verdict of UNDETERMINED ([DECISIONS.md](DECISIONS.md), point 17).
- **Earthquake stations do not settle the place.** {seismic_text(L('seismic'))}

## What else speaks against it

- The first session had predicted a mark of another test at another place, and nothing was there. Nobody had predicted this patch.
- The large air test of June 1973 left no such patch in Landsat pictures.
- Film of 6 November 1976, before the test, could have refuted the claim, but it ends 18 to 30 km west of the centre of the patch.
- Four pictures of late 1978 were to show whether the patch was gone by then. They do not agree ({', '.join(f"{x['strength']:.2f}" for x in t3c.values())} of the strength of 2 December 1976).
- We do not know what made the ground brighter. Dust would be our guess, but drying ground has nearly the same colours.

## Scorecard

| Test | Question | Result | Key number | File |
|---|---|---|---|---|
"""
    out += "".join(f"| {a} | {b} | {c} | {d} | `{e}` |\n" for a, b, c, d, e in rows)
    out += f"""
## Probability that the test made the patch

| | Stricter count | By the rule |
|---|---|---|
| **Our numbers** | **{one(v['central_strict'])}** | **{one(v['central'])}** |
| Without the book | {one(book['strict'])} | {one(book['central'])} |
| The place counts less (P at its less favourable end) | {one(s['strict_one_number_changed']['P'])} | {one(v['one_number_changed']['P'])} |
| Such a test rarely leaves a mark (m at its less favourable end) | {one(s['strict_one_number_changed']['m'])} | {one(v['one_number_changed']['m'])} |
| All numbers at their least favourable end | {one(v['least_favourable'])} | |
| Least favourable, and without the book | {one(book['least'])} | |

The verdict needs 90 % in both counts. We lead with the stricter one, because the rule behind the other is too kind to the claim: it counts only natural patches that last, and {o['hits_not_judged']} of the {look['hits']} natural cases have no later picture to see that.

The verdict is not firm. One factor of two against the claim is enough to lose it. A count of natural patches near a given point, made after the verdict, gives {100 * o['measured_lowest']:.0f} to {whole(o['measured_highest'])}. Two of the numbers, m and P, are judgements and not measurements.

## Rules first, data second

The rules of each test were on GitHub before its data were opened. The repository was private at the time. The times of the rules are GitHub's own, those of the data are our own list ([data/manifest/opened.csv](data/manifest/opened.csv)). `tools/timeline.py` compares them, and it checks that no line of [PREDICTIONS.md](PREDICTIONS.md) was ever changed or taken out.

## Reviews

Two more sessions were given the finished repository and told to find what is wrong with it. They found no fatal error, but 22 serious and 27 smaller points. Each is fixed or answered in [REVIEW.md](REVIEW.md). They are the same AI model as the author of the programs. No outside expert has checked this work. We found no earlier report of the patch, but there is one source that we could not read (number 2 below).

## What could settle it

1. **The full scan of the KH-9 frame D3C1212-400951F009** (20 November 1976). We had only the small public version, where one point is about {points[0]:.0f} by {points[1]:.0f} m on the ground near the patch. The film itself shows details of about one metre. Streaks, burnt ground or things blown over would point to the burst. The US Geological Survey sells such scans through EarthExplorer for about 30 dollars a frame. The centre of the patch lies about {100 * round(10 * film['km_from_centre_to_the_frame'])} m outside this frame, and the next frames of the same pass are not in the catalogue. The National Archives of the United States hold the original film.
2. **The full text of two sources.** Hui Zhang, "The Untold Story of China's Nuclear Weapon Development and Testing" (MIT Press, 2025), and chapter 6 of the thesis of Vipin Gupta (Imperial College, 1995, https://spiral.imperial.ac.uk/handle/10044/1/61536). The table of contents of the thesis lists the Landsat pictures before and after this test, so he may have seen the patch before us.
3. **Records of earthquake stations.** Those of ten stations in Central Asia have been digitised for this test. They could place it better.
4. **A sharper measure of how often nature does it,** fixed in advance and tried on new pictures.

## Files

- [paper/paper.pdf](paper/paper.pdf): the paper. `paper/paper.typ` is its source.
- [PREDICTIONS.md](PREDICTIONS.md): the rules and four addenda.
- [DECISIONS.md](DECISIONS.md): choices made on the way, with reasons. [REVIEW.md](REVIEW.md): what was wrong or weak in the first work and in our own.
- `code/`: every program says at its top what it does and how to start it. `results/`: all results. `figures/`: the pictures.
- `review/`: tasks, answers and keys of the three blind looks. The checksum of each key was pushed before the answer was read.
- `data/`: small cut-outs and prepared maps, and in `data/manifest/` the address, time, size and checksum of every file we fetched. The originals ({s['downloaded_gb']:.1f} GB, all free and without login) are not in the repository. [data/README.md](data/README.md) says where everything comes from and under what terms.

## To repeat it

`./rebuild.sh` works out the results again, compares them with the ones in `results/`, draws the figures, writes this page and the paper, and checks every number in the paper. It needs Python 3.12 or newer and, the first time, the internet for seven packages. It takes about two minutes.

For Tests 1 and 4 it starts from exact cut-outs of the original pictures. For Tests 2, 3, 5 and 8 it starts from prepared maps and lists, so it cannot find an error in the steps before that. To check those as well, fetch the originals with `code/fetch.py`, `code/lookalikes.py` (about 6 GB) and `code/kh9.py`. Each program says at its top how to start it.

## Who did this

Zachary J. Lewis, with Claude, an AI model that wrote the programs, ran the tests and wrote the texts. The code is under the MIT licence, the text under CC BY 4.0. The data belong to their archives.
"""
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
