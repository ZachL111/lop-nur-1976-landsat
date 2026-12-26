# Lop Nur 1976: audit of a possible burst mark in Landsat pictures

**Verdict: SUPPORTED. The test of 17 November 1976 probably made the patch, but this is not confirmed.**

Our probability is about 95 %, by the stricter of two counts. Another count, made after the verdict, gives 83 to 97 %. With the least favourable numbers it is 18 %.

On 17 November 1976 China made its largest nuclear test, about 4 megatons, in the air over its range near Lop Nur. In a Landsat 2 picture of 2 December 1976 a round patch of gravel plain there, 22 to 25 km across, is 9 % brighter than on 27 October. An earlier session of the AI system Claude took this for the mark of the test. This repository is the check of that claim, with eight tests.

The verdict hangs on one line of a book that we could read only in search extracts. Without the book it is UNDETERMINED (64 %).

![The patch in red light before the test, after it, and the change](figures/fig1_patch.png)

## What we found

- **The change is real.** It is in the original files in two versions (+9.27 and +9.26 %). On 27 other dates the same place changed by -4.6 to +3.3 %.
- **Its colours fit bright silt, not snow.** But a weather model has a thin snow cover on the plain from 8 November to 16 February, so a small doubt remains.
- **It was probably there three days after the test.** An American spy satellite photographed half of the place on 20 November 1976. By our rules this test is UNCLEAR. A second measure, which may count only against the claim, gives 0.85 ± 0.29 of the strength of 2 December (0.53 ± 0.15 before a reviewer found that it had not been measured like the other dates). The sun stood 29 degrees high, nearly as high as in October (31), so the patch is not an old mark that shows only at low sun. The ground probably changed between 27 October and 20 November.
- **A blind look put it first, but it was not fully blind.** A fresh session of the same AI model got 68 pictures from 44 days without dates. It put this patch first of 8, and named only dates after the test. It had seen the name of the place by accident. By our rule the result is UNCLEAR.
- **Nature does this too.** In the deserts around, 2.9 % of all places became brighter by at least two thirds as much from one picture to the next at low sun. A window of the size that was searched holds such a place in 25 % of all cases, and one that changed as much as the patch in 13 %. On the same plain, 17 km away, the ground brightened by 8.1 % in the spring of 1977, without a test. And there was a chance for it: in the weather model a windy day falls on 12 November, five days before the test. But stronger wind left no such patch at other times.
- **The place fits, and this decides the verdict.** Hui Zhang's book of 2025 gives the range's target for air drops as the place of this test. The target lies inside the patch, about 3 km from its centre. This was hardly a risk for the claim: we knew already that the target lies inside the patch. What we did not know was whether this bomb was aimed there. The target is not a measured burst point. We opened the book after a first verdict of UNDETERMINED ([DECISIONS.md](DECISIONS.md), point 17).
- **Earthquake stations do not settle the place.** Gupta's study of 1995 puts the test 16 km south-west of the patch, with a small error area that holds neither the patch nor the target. The International Seismological Centre lists this position as a reference, good to 5 km. If that is right, the bomb did not burst at the target. But the other solutions disagree with it: 8 km west (bulletin of 1995), 28 km south-west (a British study) and 16 km north-east (the bulletin computed anew). The 90 % error area of the last one, about 126 by 40 km, holds both the patch and the target. In Gupta's study five other air tests miss the target by 6 to 31 km, each by more than its error area allows.

## What else speaks against it

- The first session had predicted a mark of another test at another place, and nothing was there. Nobody had predicted this patch.
- The large air test of June 1973 left no such patch in Landsat pictures.
- Film of 6 November 1976, before the test, could have refuted the claim, but it ends 18 to 30 km west of the centre of the patch.
- Four pictures of late 1978 were to show whether the patch was gone by then. They do not agree (0.35, 0.14, 0.77, 0.48 of the strength of 2 December 1976).
- We do not know what made the ground brighter. Dust would be our guess, but drying ground has nearly the same colours.

## Scorecard

| Test | Question | Result | Key number | File |
|---|---|---|---|---|
| 1 | The change is in the original files | PASS | present processing: +9.27 %; older processing: +9.26 % | `results/test1_files.json` |
| 2 | The same place on all other dates | UNCLEAR | 27 control dates, -4.6 to +3.3 %; by the strength, at the limit: 22 November 1978 | `results/place.json` |
| 3 | When the ground changed | UNCLEAR | three days before: NO DATA; equal sun: s = +0.23, error 0.20 | `results/place.json` |
| 4 | Snow or frost | PASS | 2 December 1976: snow worse than silt by 14.0 in chi-square; 21 December 1976: snow worse than silt by 14.2 in chi-square | `results/test4_snow.json` |
| 5 | How often nature does it | UNCLEAR | 304 hits in 10,460 places (2.9 %, upper limit 3.6 %) | `results/lookalikes.json` |
| 6 | A look by someone who does not know | UNCLEAR | its first three areas lie 1.1, 24.8 and 30.9 km from C | `results/test6_blind.json` |
| 7 | Records of the burst point | PASS | written records: PASS; KH-9, 20 November 1976: NO DATA; KH-9, September 1976 against 1977: NO DATA | `results/test7_records.json` |
| 8 | Three days after the test (KH-9) | UNCLEAR | s = +1.14 ± 1.14 (2 December = 1), contrast +14.0 %, 49 % of the inner circle seen | `results/test8_kh9.json` |

## Probability that the test made the patch

| | Stricter count | By the rule |
|---|---|---|
| **Our numbers** | **94.6 %** | **98.2 %** |
| Without the book | 63.8 % | 84.2 % |
| The place counts less (P at its less favourable end) | 74.6 % | 89.9 % |
| Such a test rarely leaves a mark (m at its less favourable end) | 87.6 % | 95.5 % |
| All numbers at their least favourable end | 17.7 % | |
| Least favourable, and without the book | 6.4 % | |

The verdict needs 90 % in both counts. We lead with the stricter one, because the rule behind the other is too kind to the claim: it counts only natural patches that last, and 131 of the 304 natural cases have no later picture to see that.

The verdict is not firm. One factor of two against the claim is enough to lose it. A count of natural patches near a given point, made after the verdict, gives 83 to 97 %. Two of the numbers, m and P, are judgements and not measurements.

## Rules first, data second

The rules of each test were on GitHub before its data were opened. The repository was private at the time. The times of the rules are GitHub's own, those of the data are our own list ([data/manifest/opened.csv](data/manifest/opened.csv)). `tools/timeline.py` compares them, and it checks that no line of [PREDICTIONS.md](PREDICTIONS.md) was ever changed or taken out.

## Reviews

Two more sessions were given the finished repository and told to find what is wrong with it. They found no fatal error, but 22 serious and 27 smaller points. Each is fixed or answered in [REVIEW.md](REVIEW.md). They are the same AI model as the author of the programs. No outside expert has checked this work. We found no earlier report of the patch, but there is one source that we could not read (number 2 below).

## What could settle it

1. **The full scan of the KH-9 frame D3C1212-400951F009** (20 November 1976). We had only the small public version, where one point is about 12 by 13 m on the ground near the patch. The film itself shows details of about one metre. Streaks, burnt ground or things blown over would point to the burst. The US Geological Survey sells such scans through EarthExplorer for about 30 dollars a frame. The centre of the patch lies about 200 m outside this frame, and the next frames of the same pass are not in the catalogue. The National Archives of the United States hold the original film.
2. **The full text of two sources.** Hui Zhang, "The Untold Story of China's Nuclear Weapon Development and Testing" (MIT Press, 2025), and chapter 6 of the thesis of Vipin Gupta (Imperial College, 1995, https://spiral.imperial.ac.uk/handle/10044/1/61536). The table of contents of the thesis lists the Landsat pictures before and after this test, so he may have seen the patch before us.
3. **Records of earthquake stations.** Those of ten stations in Central Asia have been digitised for this test. They could place it better.
4. **A sharper measure of how often nature does it,** fixed in advance and tried on new pictures.

## Files

- [paper/paper.pdf](paper/paper.pdf): the paper. `paper/paper.typ` is its source.
- [PREDICTIONS.md](PREDICTIONS.md): the rules and four addenda.
- [DECISIONS.md](DECISIONS.md): choices made on the way, with reasons. [REVIEW.md](REVIEW.md): what was wrong or weak in the first work and in our own.
- `code/`: every program says at its top what it does and how to start it. `results/`: all results. `figures/`: the pictures.
- `review/`: tasks, answers and keys of the three blind looks. The checksum of each key was pushed before the answer was read.
- `data/`: small cut-outs and prepared maps, and in `data/manifest/` the address, time, size and checksum of every file we fetched. The originals (8.5 GB, all free and without login) are not in the repository. [data/README.md](data/README.md) says where everything comes from and under what terms.

## To repeat it

`./rebuild.sh` works out the results again, compares them with the ones in `results/`, draws the figures, writes this page and the paper, and checks every number in the paper. It needs Python 3.12 or newer and, the first time, the internet for seven packages. It takes about two minutes.

For Tests 1 and 4 it starts from exact cut-outs of the original pictures. For Tests 2, 3, 5 and 8 it starts from prepared maps and lists, so it cannot find an error in the steps before that. To check those as well, fetch the originals with `code/fetch.py`, `code/lookalikes.py` (about 6 GB) and `code/kh9.py`. Each program says at its top how to start it.

## Who did this

Zachary J. Lewis, with Claude, an AI model that wrote the programs, ran the tests and wrote the texts. The code is under the MIT licence, the text under CC BY 4.0. The data belong to their archives.
