# Lop Nur 1976: audit of a possible burst mark in Landsat pictures

**Verdict: SUPPORTED. The test of 17 November 1976 probably made the patch, but this is not confirmed.**

On 17 November 1976 China set off its largest nuclear test, about 4 megatons, in the air over the Lop Nur range. In a Landsat 2 picture of 2 December 1976 a patch of gravel plain there, 22 to 25 km across, is 9 % brighter than on 27 October. An earlier working package read this as the mark of the test. This repository is the audit of that claim. The rules of each test were on GitHub before its data were opened (`PREDICTIONS.md`).

![The patch in red light before the test, after it, and the change](figures/fig1_patch.png)

## What we found

- **The change is real.** It is in the original files in two versions (+9.27 and +9.26 %). On 27 other dates the same place changed by -4.6 to +3.3 %.
- **It is not snow.** The colours fit bright silt, not snow, on both December dates.
- **It was probably there three days after the test.** A declassified KH-9 film picture of 20 November 1976 shows it with 0.53 of its strength of 2 December, with an error of 0.15. The highest value at 28 other places is 0.33. The film was taken with the sun 29 degrees high, nearly as high as in October (31) and much higher than in December (20 to 22), so this is not an old change that only shows at low sun. The ground changed between 27 October and 20 November. Landsat cannot say more, because its pictures of 14 and 15 November are clouded.
- **Someone who did not know put it first.** A blind look at 68 pictures from 44 days put this patch first of 8, 1.1 km from the centre in the package, and named only pictures from after the test.
- **But nature does this too.** In the deserts around, 2.9 % of all places became brighter by at least two thirds as much from one picture to the next at low sun. A window of the size that was searched holds at least one such place in 25 % of all cases, and in 13 % one that changed as much as the patch. And there was a chance for it: between 27 October and 20 November the weather model ERA5 has one windy day, 12 November, with 7 hours above 10 m/s and gusts of 18 m/s. That was five days before the test.
- **The burst point.** Hui Zhang's book of 2025 gives the target circle of the range for air drops, called G0, as the place of this test. It lies 3.3 km from the centre of the patch, inside it. This is the point the bomb was aimed at, not a measured burst point. We opened the book, and only in the extracts of a book search, after a first verdict that did not allow a publication. The rule for such records had been on GitHub before (`DECISIONS.md`, point 17). Two blind looks, which did not know of each other, found the target itself in the film picture of 11 September 1976: a ring of bright dots with a cross inside, where tracks meet, less than 100 m from the point in the book. So it was freshly marked two months before the test. The small public versions of the film show no burst mark that counts by our rules.
- **The seismic positions do not settle the place.** They do not agree with each other. The bulletin of 1995 puts the test 8 km west of the patch, and Gupta's study of 1995 puts it 16 km south-west, with a small error area that does not hold the patch. The bulletin computed anew puts it 16 km north-east, with an error area of 63 by 20 km that holds both the patch and the target. The positions of the five other air tests in Gupta's study miss the target by 6 to 31 km, each by more than its error area allows.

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

| | |
|---|---|
| Central, by the rule | 98.2 % |
| Stricter, with every hit of nature counted (Addendum 1) | 94.6 % |
| Least favourable numbers everywhere | 18 % |

The verdict needs 90 % in the first two lines. The number that moves the result most is how much the place speaks for the test: at its less favourable end the central value is 89.9 %. Two of the numbers behind this, the chance that such a test leaves a mark and the weight of the place, are judgements and not measurements.

The film of 20 November was read more closely after its test had been judged (sun height, edge of the film). If this counted as a pass of Tests 3 and 8, the first two lines would be 99.6 % and 98.7 %. We give this only for information, because it was not in the rules.

## Publication

The rule for publishing (`PREDICTIONS.md`, section 5) also asks for a hostile review without an open fatal point and for a check that nobody has published the same finding before. See `REVIEW.md`.

## What could settle it

1. **The full scan of the KH-9 frame D3C1212-400951F009** (20 November 1976). We only had the small public version, where one point is about 12 by 13 m on the ground near the patch. The film itself shows details of about one metre. Streaks, burnt ground or things blown over would point to the burst. The US Geological Survey sells such scans on order through EarthExplorer, for about 30 dollars a frame. The centre of the patch lies about 200 m outside this frame. The next frames of the same pass are not in the catalogue. The National Archives of the United States hold the original film.
2. **The full text of two sources.** Hui Zhang, "The Untold Story of China's Nuclear Weapon Development and Testing" (MIT Press, 2025), which we read only in extracts, and chapter 6 of the thesis of Vipin Gupta (Imperial College, 1995, https://spiral.imperial.ac.uk/handle/10044/1/61536), which we could not open. Its table 6.4 lists the Landsat pictures before and after this test, so he may have seen the patch before us.
3. **A sharper measure of how often nature does it,** fixed in advance and tried on new pictures.

## Files

- `paper/paper.pdf`: the paper. `paper/paper.typ` is its source.
- `PREDICTIONS.md`: rules and four addenda, never changed afterwards. The Git history shows when each was pushed.
- `DECISIONS.md`: choices made on the way, with reasons. `REVIEW.md`: what is wrong or weak in the package and in our own work.
- `code/`: every program says at its top what it does and how to start it. `results/`: all results. `figures/`: the pictures.
- `review/`: tasks, answers and keys of the three blind looks. The checksum of each key was pushed before the answer was read.
- `data/`: small exact cut-outs of the originals, and in `data/manifest/` the address, time, size and checksum of every file we fetched. The originals themselves (8.5 GB, all free and without login) are not in the repository. `data/README.md` says where everything comes from and under what terms.

## To repeat it

`./rebuild.sh` works out the results again from the cut-outs, compares them with the ones in `results/`, draws the figures, writes this page and the paper, and checks every number in the paper. It needs Python 3.12 or newer and, the first time, the internet for seven packages. A few results need the full originals. They are taken as they are kept, and the script names them. To make those as well, fetch the originals with `code/fetch.py`, `code/lookalikes.py` and `code/kh9.py`. Each program says at its top how to start it.

## Who did this

Zachary J. Lewis, with Claude, an AI model that wrote the programs, ran the tests and wrote the texts. The three blind looks were done by separate sessions of the same model. No other person has checked this work.
