# Lop Nur 1976: audit of a possible burst mark in Landsat pictures

**Verdict: UNDETERMINED. The change of the ground is real, but we cannot show that the test made it.**

On 17 November 1976 China set off its largest nuclear test, about 4 megatons, in the air over the Lop Nur range. In a Landsat 2 picture of 2 December 1976 a patch of gravel plain there, about 22 km across, is 9 % brighter than on 27 October. An earlier working package read this as the mark of the test. This repository is the audit of that claim. The rules of each test were on GitHub before its data were opened (`PREDICTIONS.md`).

## What we found

- **The change is real.** It is in the original files in two versions (+9.27 and +9.26 %). On 27 other dates the same place changed by -4.6 to +3.3 %.
- **It is not snow.** The colours fit bright silt, not snow, on both December dates.
- **It was very probably there three days after the test.** A declassified KH-9 film picture of 20 November 1976 shows it with 0.53 of its strength of 2 December, with an error of 0.15. The highest value at 28 other places is 0.33. The film was taken with the sun 29 degrees high, nearly as high as in October (31) and much higher than in December (20 to 22), so this is not an old change that only shows at low sun. The ground changed between 27 October and 20 November. Landsat cannot say more, because its pictures of 14 and 15 November are clouded.
- **Someone who did not know put it first.** A blind look at 22 pictures put this patch first of 8, 1.1 km from the centre in the package, and named only pictures from after the test.
- **But nature does this too.** In the deserts around, 2.9 % of all places changed as much from one picture to the next at low sun. A window of the size that was searched holds at least one such place in 25 % of all cases. And there was a chance for it: between 27 October and 20 November the weather model ERA5 has one windy day, 12 November, with 7 hours above 10 m/s and gusts of 18 m/s. That was five days before the test.
- **The burst point.** We found no published position of the burst that does not come from earthquake stations. The small public versions of the declassified film show no burst mark that counts by our rules. But two blind looks, which did not know of each other, found the same built target in the film picture of 11 September 1976: a ring of bright dots with a cross inside, where tracks meet. It lies less than 100 m from the published target of the hydrogen bomb drop of 27 December 1968 and 3.4 km from the centre of the patch. So a target for bombs from aircraft lies inside the patch and was kept up two months before the test. We found no source that says that the bomb of 17 November 1976 was dropped there. The seismic positions lie 8 and 16 km from the patch.

## Scorecard

| Test | Question | Result | Key number | File |
|---|---|---|---|---|
| 1 | The change is in the original files | PASS | present processing: +9.27 %; older processing: +9.26 % | `results/test1_files.json` |
| 2 | The same place on all other dates | UNCLEAR | 27 control dates -4.6 to +3.3 %; at the limit: 1978-11-22 | `results/place.json` |
| 3 | When the ground changed | UNCLEAR | three days before: NO DATA; equal sun: s = +0.23, error 0.20 | `results/place.json` |
| 4 | Snow or frost | PASS | 1976-12-02: snow worse than silt by 14.0 in chi-square; 1976-12-21: snow worse than silt by 14.2 in chi-square | `results/test4_snow.json` |
| 5 | How often nature does it | UNCLEAR | 304 hits in 10460 places (2.9 %, upper limit 3.6 %) | `results/lookalikes.json` |
| 6 | A look by someone who does not know | UNCLEAR | area 1: 1.1 km from C; area 2: 24.8 km from C; area 3: 30.9 km from C | `results/test6_blind.json` |
| 7 | Records of the burst point | NO DATA | written records: NO DATA; KH-9, 20 November 1976: NO DATA; KH-9, September 1976 against 1977: NO DATA | `results/test7_records.json` |
| 8 | Three days after the test (KH-9) | UNCLEAR | s = +1.14 ± 1.14 (2 December = 1), contrast +14.0 %, 49 % of the inner circle seen | `results/test8_kh9.json` |

## Probability that the test made the patch

| | |
|---|---|
| Central, by the rule | 84 % |
| Stricter, with every hit of nature counted (Addendum 1) | 64 % |
| Least favourable numbers everywhere | 6.4 % |

The verdict needs 90 % in the first two lines. The number that moves the result most is how much the place speaks for the test: at its less favourable end the central value is 47 %. Two of the numbers behind this, the chance that such a test leaves a mark and the weight of the place, are judgements and not measurements.

The film of 20 November was read more closely after its test had been judged (sun height, edge of the film). If this counted as a pass of Tests 3 and 8, the first two lines would be 95.8 % and 88 %. We give this only for information, because it was not in the rules.

## Why this is not published

The rule fixed before the work (`PREDICTIONS.md`, section 5) allows it only for SUPPORTED or CONFIRMED. A paper that says "the test made this patch" would claim more than we can show.

## What could settle it

1. **The full scan of the KH-9 frame D3C1212-400951F009** (20 November 1976). We only had the small public version, where one point is about 12 by 13 m on the ground near the patch. The film itself shows details of about one metre. Streaks, burnt ground or things blown over would point to the burst. The US Geological Survey sells such scans on order through EarthExplorer, for about 30 dollars a frame. The centre of the patch lies about 170 m outside this frame. The next frames of the same pass are not in the catalogue. The National Archives of the United States hold the original film.
2. **A record of the target.** Hui Zhang, "The Untold Story of China's Nuclear Weapon Development and Testing" (MIT Press, 2025), pages 236 to 240, and chapter 6 of the thesis of Vipin Gupta (Imperial College, 1995, https://spiral.imperial.ac.uk/handle/10044/1/61536). We could not open either of them.
3. **A sharper measure of how often nature does it,** fixed in advance and tried on new pictures.

## Files

- `PREDICTIONS.md`: rules and four addenda, never changed afterwards. The Git history shows when each was pushed.
- `DECISIONS.md`: choices made on the way, with reasons. `REVIEW.md`: what is wrong or weak in the package and in our own work.
- `code/`: every program says at its top what it does and how to start it. `results/`: all results. `figures/`: the pictures.
- `review/`: tasks, answers and keys of the three blind looks. The checksum of each key was pushed before the answer was read.
- `data/manifest/`: address, time, size and checksum of every file we fetched. The files themselves (2.7 GB, all free and without login) are not in the repository.

To repeat it: Python 3.12, `pip install -r requirements.txt`, then `code/fetch.py`, `code/test1_files.py`, `code/place.py`, `code/test4_snow.py`, `code/lookalikes.py`, `code/kh9.py`, `code/test8_kh9.py`, `code/kh9_marks.py`, `code/test7.py`, `code/verdict.py` and `code/report.py`.

## Who did this

Zachary J. Lewis, with Claude, an AI model that wrote the programs, ran the tests and wrote the texts. The three blind looks were done by separate sessions of the same model. No other person has checked this work.
