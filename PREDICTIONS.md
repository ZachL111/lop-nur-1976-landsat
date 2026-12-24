# Tests and rules, fixed before the new data were opened

Subject: a patch of gravel plain on China's Lop Nur test range, about 22 km across, that is brighter in Landsat 2 pictures of December 1976 than in October 1976. China's largest nuclear test, about 4 Mt, took place in between, on 17 November 1976. An earlier working session found the patch and handed over a package of notes, 44 picture crops and one program. This repository holds the audit of that package and what followed from it.

Everything in the first section was known before these rules were written. Everything in the tests marked "new data" was not.

## 1. What was known when these rules were written

From the package (one measure, band 5, red light):
- The "contrast" of a picture is the mean change within 10 km of the patch centre minus the mean change at 14 to 22 km, in percent of the brightness on 27 October 1976. Before that a straight line is fitted to the ground more than 22 km away, so that sun height and sensor differences drop out.
- 2 December 1976: +9.3 %. 21 December 1976: +8.1 % (three quarters of the patch in the picture). 13 February 1977: +2.3 %. 2 March: -0.4 %. 7 April: +1.5 %. 31 May: -0.1 %. 16 September: -2.8 %.
- Nine control dates between October 1972 and September 1977: mean -0.6 %, standard deviation 1.2 %, highest +0.4 %.
- Centre of the patch: 40.8070 N, 89.7551 E (UTM zone 45 N: 732394 E, 4520991 N). Called C below.
- Change on 2 December in the other bands, in percent of the raw pixel values: band 4 +6.6, band 5 +9.3, band 6 +2.3, band 7 +10.8.
- The centre and the two circles were chosen after the change had been seen. The first session had expected a mark elsewhere, and that prediction had failed.
- The test of 27 June 1973 (2 to 3 Mt) left no such mark in the picture of 30 June 1973.

What the audit had already done:
- The checksums of the package agree and its program gives the same numbers again.
- We read the lists of Landsat pictures (dates, cloud estimates, sun heights, outlines). 106 pictures touch the patch, 61 of them hold its centre. The package used 24. Not used, among others: 14 November 1976, three days before the test (cloud estimates 52 and 84 %), 3 and 20 March 1977, and seven pictures of November and December 1978 that hold only the northern edge.
- We looked at small versions of twelve crops of the package. 15 November and 3 December 1976 are clouded over the patch.
- We read Gupta (1995). He used no Landsat 2 picture. He places the test of 17 November 1976 from seismic records at 40.696 N, 89.627 E, which is 16 km south-west of C and far outside his 95 % ellipse in that direction. The seismic bulletin he quotes gives 40.782 N, 89.661 E, 8 km west of C. A British solution shown in his Figure C.2 lies about 27 km south-west of C.
- The strong signals all come from pictures with a very low sun (22 degrees or less). The package did not consider that an older change of the ground, one that shows only at low sun, would look the same.

## 2. Measures used in the tests

- Main measure K: the contrast as the package defines it, centre C, circles of 10 km and 14 to 22 km, straight-line match on ground more than 22 km away inside a window of 80 by 75 km, whole-pixel shift from the gradient images. Written anew, from the original files.
- Pattern strength s, for pictures that show only part of the patch: the slope of the picture's change map against the change map of 2 December 1976, over all clear ground within 22 km of C that both show, smoothed over 1 km, with a free constant. The change is taken against the median of the usable control pictures, leaving out the picture itself. s = 1 means the same pattern as on 2 December, s = 0 none. Its error is the spread of s among the controls.
- Usable picture: scatter of the match at most 12 % of the ground's brightness and a shift that is clearly found (peak at least 6 robust standard deviations).
- Clear ground: fine texture (detail smaller than about 1 km) agrees with the reference picture, correlation at least 0.5 and slope at least 0.75 of the slope outside, after bad scan lines are taken out. This is judged by the program, not by eye. In the crops at hand it separates clear from clouded pictures without exception.
- Control dates: all usable pictures before 17 November 1976 or more than six months after it. Several pictures of one date count once.

## 3. Tests

### Test 1. Is the change in the original files? (new data)
Data: the pictures of 27 October and 2 December 1976 as files from the US Geological Survey, in its present processing (Collection 2) and in the older one (Collection 1), from two different hosts.
PASS: K in band 5 between +7.3 and +11.3 % in both. FAIL: below +4.6 % in either. UNCLEAR: anything else.

### Test 2. The same place on all other dates (new data for most dates)
Data: band 5 of all pictures that touch the patch.
PASS: no control date reaches K = +6.2 % (two thirds of 2 December). Pictures that show less than a fifth of the inner circle are judged by s, limit 0.67. FAIL: two or more control dates reach it. UNCLEAR: exactly one.

### Test 3. When did the ground change? (new data)
a. Three days before the test, 14 November 1976. If at least 15 % of the ground within 12 km of C is clear: PASS if s is below 0.33 and below 0.5 with two standard errors added; FAIL if s is above 0.67; UNCLEAR in between. Otherwise NO DATA. A FAIL would mean that the patch is older than the test, and that would end the claim.
b. At equal sun. The pictures of 2 and 3 March 1977 (sun 31 to 32 degrees) against those of 27 and 28 October 1976 (30 to 31 degrees). PASS if s is at least 0.15 and at least two standard errors above zero: then something on the ground did change after October, whatever the sun does. Otherwise UNCLEAR, because a mark may simply have faded by March. The standard error comes from pairs of control dates with suns within 5 degrees of each other.
c. Two years later at low sun, November and December 1978, northern edge only. If at least 10 % of the ground within 12 km of C is covered: s below 0.33 means the patch was temporary, above 0.67 that it was lasting. This decides the wording, not the verdict.
Test 3 as a whole: PASS if a or b passes and a does not fail. FAIL if a fails. Otherwise UNCLEAR, or NO DATA if neither can be done.

### Test 4. Snow or frost? (new data for 21 December, for the weather and for the reference spectra)
Data: bands 4 to 7 as reflectance; ERA5 weather reanalysis and station reports.
The change of the patch in four bands is fitted twice with one free strength: once with the difference between snow and this ground, once with the difference between the bright silt next to the plain and this ground. The error comes from the same numbers on control dates (their covariance, half of it moved to the diagonal). Snow: from snow in the same pictures if there is any that is not saturated, otherwise 0.80, 0.78, 0.74 and 0.62 in bands 4 to 7.
PASS: for 21 December the snow fit is worse than the silt fit by at least 6 in chi-square, and for 2 December snow does not fit better. FAIL: for either date the snow fit is better by at least 6. UNCLEAR: anything else, or both fits bad (chi-square above 20).
The weather is reported beside it: snowfall and temperature at the patch from 28 October to 21 December 1976.

### Test 5. How often does nature make such a patch? (new data)
Data: all pairs of successive pictures of the same place in the deserts around (85.5 to 99.5 E, 38.5 to 44 N), July 1972 to December 1978, cloud estimate at most 20 %, 9 to 120 days apart, both terrain corrected: 555 pairs. Resolution 240 m.
Trial places: a grid of 10 km. A place counts if its inner circle is fully in both pictures (90 %), its ring mostly (60 %), the ground is as even as at the patch (standard deviation within 10 km at most 16 % of the mean), the match is usable, and the inner circle is clear ground in both pictures.
Hit: K of +6.2 % or more. The hit lasts if the next usable picture (at most 120 days later) still shows +3.1 % or more against the first.
The real case (places within 40 km of C, pairs around 17 November 1976) is left out.
Two groups: pairs whose later picture has the sun below 30 degrees, as in the real case, and all pairs. The rule uses the group with the higher rate.
PASS: 95 % upper limit of the hit rate per place at most 2.5 %. FAIL: hit rate 5 % or more. UNCLEAR: in between. Errors by drawing whole pairs again and again, because places in one pair are not independent.
Also reported: how often a window of 80 by 75 km holds at least one hit. That is the chance that enters the verdict, because the first session searched such a window.

### Test 6. A look by someone who does not know (new)
A fresh session of the AI gets the usable pictures of the place under random names, with the sun height of each, and nothing else: no dates, no place, no word about tests. It is asked which areas of 10 to 40 km change in brightness against their surroundings, and in which pictures.
PASS: among its first three areas is one whose centre lies within 5 km of C, brighter in both pictures of 2 and 21 December 1976 and in at most two other dates. FAIL: it names no such area within 10 km of C. UNCLEAR: anything else.

### Test 7. Where was the test of 17 November 1976? (new)
Data: records that give the burst point or target without the seismic network, such as declassified reports on pictures from US satellites, or Chinese accounts.
PASS: a record puts it within 8 km of C. FAIL: a record with a stated or evident accuracy of 3 km or better puts it more than 12 km from C. UNCLEAR: records contradict each other. NO DATA: none found.
The seismic positions are already known and count against the claim. They enter the verdict as a fixed number (below), not as a test.

## 4. Verdict

Odds that the test of 17 November 1976 made the patch, against everything else (snow, dust, water, an older change, an error in the data):

odds = m x P / w x (one number for each test)

| input | central | least favourable |
|---|---|---|
| m: chance that such a test leaves a mark that we see two weeks later. The one other megaton test with pictures left none | 0.25 | 0.1 |
| P: place. The centre is 3 km from the site of the first test of 1964 and 5 km from the point Gupta gives for 1973, but 8, 16 and 27 km from the three seismic positions | 3 | 0.5 |
| w: chance that nature puts such a patch anywhere in the window in one such interval | rate of lasting hits per window, (hits + 0.5) / (windows + 1) | 95 % upper limit of the rate of all hits per window |
| Test 1 | must pass, otherwise no verdict | same |
| Test 2 | PASS 1.5, UNCLEAR 0.6, FAIL 0.2 | square root of a number above 1, others as they are |
| Test 3 | PASS 2, UNCLEAR 0.7, NO DATA 0.8, FAIL 0.02 | same way |
| Test 4 | PASS 2, UNCLEAR 0.7, FAIL 0.1 | same way |
| Test 6 | PASS 1.5, UNCLEAR 0.7, FAIL 0.3 | same way |
| Test 7 | PASS 10, UNCLEAR or NO DATA 1, FAIL 0.1 | same way |

Scale, the same as in our work on the test of 1980:
- CONFIRMED: at least 99 % central and 90 % least favourable, and Tests 1, 2, 3, 4 and 5 passed.
- SUPPORTED: at least 90 % central and no test failed.
- UNDETERMINED: anything else.
- REFUTED: at most 10 % central.

Also given: which single number moves the result most.

The numbers m and P were chosen by us with the known facts in view. They are judgements, not measurements.

## 5. When we publish

Only if the verdict is SUPPORTED or CONFIRMED, no fatal point of the final hostile review is left open, and nobody has published the same finding before. If somebody has, the paper must say so and claim no more than an independent check. Otherwise the repository stays private and the author is told why.

## 6. Order of work

1. These rules are committed and pushed before any file for the tests is opened.
2. Every file is entered in data/manifest with source, time and checksum before it is analysed.
3. If a rule turns out to be bad after its data were seen, it is not changed. The result is given under the old rule and, marked as such, under a better one.

## Addendum 1, 24 December 2026, after Tests 1 to 4 and before the run of Test 5

A technical check of the program on the one pair that we already knew showed a weakness of our rule for w. Test 5 follows each place in the pictures of one path and row. There the next usable picture after 2 December 1976 is that of 2 March 1977, and its contrast is only +0.4 %. So our own patch would not count as a lasting hit by the measure of Test 5. It lasts only because the neighbouring path saw it on 21 December 1976. The rate of lasting hits is therefore too small a number for w and helps the claim.

The rule stays, and its result will be given. Next to it we will always give the stricter probability with the rate of all hits, w = (windows with a hit + 0.5) / (windows + 1). The verdict is SUPPORTED only if the stricter probability is at least 90 % too, and CONFIRMED only if it is at least 99 %.

Known when this was written: the results of Tests 1 to 4, the contrast at the places of the pair of 27 October and 2 December 1976, and nothing else from Test 5. Tests 6 and 7 were still running.

## Addendum 2, 24 December 2026, after Tests 1 to 5 and before any KH-9 picture is opened

The US Geological Survey lists declassified pictures of the American photo satellite KH-9 (mission 1212) that hold the patch: one frame of 20 November 1976, three days after the test (D3C1212-400951F009, by its catalogue corners from 5 km south to 21 km north of C), and older ones of 27 July (100161A012, 100161F011), 11 September (300532A001, 300532A002) and 29 September 1976 (300655A002). The full pictures are not scanned yet and would have to be ordered. Previews of 3 to 11 MB are public. The next frames in the south, 400951F010 to F012 and 400951A010 and later, are missing from the catalogue.

Known when this was written: the results of Tests 1 to 5, the catalogue entries and the file sizes. In the list of results we saw a stamp-sized picture of each frame, too small to show anything. Tests 6 and 7 were still running.

### Test 8. Was the patch there three days after the test? (new data)
Data: the previews of the frame of 20 November and of the five older frames.
Each preview is lined up with the Landsat picture of 27 October 1976 by its ground detail (a smooth map along and across the strip), averaged to 240 m, and matched in brightness on the ground more than 14 km from C inside the window of 80 km from west to east: a smooth curve for the film, a slow trend of second degree along the strip and of first degree across it. The change map of 20 November against the mean of the older frames is compared with the pattern of 2 December 1976: strength s over the ground within 22 km of C, with a free constant.
Error: the spread of the same s for changes between the older frames, and for the pattern moved to at least eight other places on the same frame of 20 November, more than 30 km from C, where the ground is as even. The larger of the two spreads is used.
PASS: s at least 0.5 and at least 3 errors above zero. FAIL: s below 0.25 and s plus 2 errors below 0.5, and no new mark within 12 km of C by the reading below. Then the patch was not there three days after the test, and the test did not make it. UNCLEAR: anything else. NO DATA: the preview cannot be lined up to 500 m or better, or cloud covers more than half of the ground within 10 km of C that the frame holds.
Numbers for the verdict: PASS 1.5, UNCLEAR and NO DATA 1, FAIL 0.05. A PASS counts little, because a natural patch of these five weeks would also have been there with a chance of about two thirds.

### How the frame of 20 November is read for Test 7
A burst mark in this picture would be a record of the burst point that does not come from the seismic network. We do not read it ourselves. A fresh session of the AI gets crops of about 80 km length from all six frames and at least six more crops from other parts of the frames of 20 November and September, all under random names, without dates, places or a word about tests, and with C not in the middle. It is asked in which crops there is a mark with a centre (rays, rings or a round spot of 0.3 to 30 km) and where that centre is.
It counts as the burst point if the session names a mark with rays, rings or a distinct inner spot in the crop of 20 November that holds C, if no older frame shows the same mark at the same place, and if it names such marks in at most one of the other crops. A round area without anything that shows its centre is not enough, because that is the patch itself. The point is then judged by the rule of Test 7: PASS within 8 km of C, FAIL more than 12 km away, UNCLEAR in between. If no such mark is named, the picture gives NO DATA for Test 7. We say what we see ourselves, but it does not count.

## Addendum 3, 24 December 2026, before the frame of 20 November was measured at C

The older KH-9 frames turned out to be a poor picture of the time before. In both frames of 27 July a cloud and its shadow lie right over C, the scans of 11 September have bright bands across the film, and the frame of 29 September is clouded and cannot be lined up. The frame of 20 November is free of cloud (all 247 tiles match Landsat, to 27 m) and holds the ground from C to the north, about half of the inner circle.

Test 8 is run as written, and its result counts. Because its error will be large, we add a second measure, 8b:
- The frame of 20 November is compared directly with the Landsat picture of 27 October, with the same curve and trend. In the comparison with the pattern of 2 December, a smooth trend of third degree within 22 km of C is left free instead of a constant, and points beyond 4 standard deviations are left out.
- This choice was made on 28 places on the same frame, 30 to 120 km from C, where s should be zero. With a constant the spread of s was 0.33, with the third degree 0.15. The ground within 14 km of C was left out of all these trials. We have not measured, drawn or looked at the frame of 20 November within 30 km of C.
- Error: the spread of s over these places. "There": s at least 0.5 and at least 3 errors. "Not there": s below 0.25 and s plus 2 errors below 0.5. Otherwise unclear.
- 8b was chosen after the rules and can therefore only count against the claim. If it says "not there", Test 8 gets the number of FAIL in the verdict, whatever the test as written says. If it says "there", the verdict does not change, and we only say what it would be.

## Addendum 4, 24 December 2026, before any of the frames named here is opened

A wider search of the catalogue shows many more KH-9 frames of the test range. Two groups matter. The whole range was photographed on 11 September 1976, ten weeks before the test, and again on 24 July, 26 August and 16 September 1977. And frames of 6 November 1976, eleven days before the test, end near the western rim of the patch. We know only the list with dates and corners. The answer of the blind look at the 13 strips (Addendum 2) is not in yet.

### Test 7, second part: a new burst mark between September 1976 and summer 1977
A test of 4 megatons may leave a mark on the ground with a visible centre. If there is one, it must be missing on 11 September 1976 and present in 1977. This finds the burst point without the seismic network, and it can speak against the claim as well as for it.
Pictures: squares of 40 by 40 km at 16 m, put together from the public previews, lined up with Landsat, frames matched in brightness by a trend of first degree against Landsat of 27 October 1976. Always two pictures of the same square from two dates, in random order, under random names, without dates or places.
- Three target pairs, square with C off the middle: 11 September 1976 with 24 July, 26 August and 16 September 1977.
- Three control pairs, same place, no test between the two dates: 25 March and 11 May 1978, 18 March and 5 May 1979, 5 May and 6 June 1979.
- Three control pairs in a square about 45 km west of C: 11 September 1976 with 24 July 1977 and with 16 September 1977, 11 May 1978 with 5 May 1979.
If a date cannot be lined up or is clouded over more than half of the square, the pair is left out or, for a control pair, replaced by the nearest other date without a test in between. That is decided before the session starts.
A fresh session of the AI is asked for each pair which marks with a centre (rays, rings or a distinct round spot) are in one picture and not in the other, or are clearly bigger or fresher in one, where their centres are, and how sure it is. Only marks with at least 50 % count.
- A new mark is one that is named in at least two of the target pairs, in the 1977 picture, at places less than 1.5 km apart.
- PASS: there is a new mark within 8 km of C and none more than 12 km away. FAIL: there is a new mark more than 12 km from C and none within 8 km. UNCLEAR: anything else with a new mark. NO DATA: no new mark, or the session names two or more marks of the same kind in the six control pairs.
- Another test, on 26 September 1976 with about 200 kilotons, also lies between the dates. The Landsat pictures of 10, 27 and 28 October 1976 are looked at for the mark. If it is there in October, it is not from 17 November and does not count. If it is missing in October and there in December, PASS counts 10 and FAIL 0.1 as in the rules. If Landsat cannot tell, PASS counts 5 and FAIL 0.2.
- Both parts of Test 7 and the written records are judged each on its own. If they contradict each other, Test 7 is UNCLEAR. If at least one gives PASS and none FAIL, it is PASS, and the other way round.

### Measure 8c: was the patch there on 6 November?
Data: the frames of 6 November 1976 (operation 843, frames F009 to F012 and A010 to A013). If one of them holds at least 15 % of the inner circle, s is measured as in 8b against Landsat of 27 October, on the ground that the frame holds, with the error from other places on the same frame.
If the patch was already there (s at least 0.5 and at least 3 errors), it is older than the test, and the claim is refuted whatever the other tests say. Any other result does not change the verdict and is only reported.
