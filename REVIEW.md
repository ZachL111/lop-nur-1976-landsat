# Review of the 1976 package and of our own audit

The package came from an earlier working session of the same AI model. It claims that a patch of gravel plain on the Lop Nur test range, about 22 km across, became 9 % brighter between 27 October and 2 December 1976, and that China's largest nuclear test (about 4 megatons, 17 November 1976) made it. It gives 95 % for the change and 70 % for the cause.

This file lists what we found wrong or weak, first in the package, then in our own work. Numbers come from `results/`, the rules from `PREDICTIONS.md`.

## A. The package

| No. | Point | What came out |
|---|---|---|
| 1 | Are the files complete and does the program give the numbers? | Yes. All 73 checksums agree, and the program gives every number again (three differ by one part in a million). |
| 2 | It worked with cut pictures from a data service, not with the original files. | We used the original files in two versions from two hosts. The change is there in both: +9.27 % and +9.26 %. |
| 3 | Only 24 of the 61 pictures that hold the centre were used, and the choice was not explained. | We took all 106 pictures that touch the patch. The 27 control dates scatter more than the 9 of the package (standard deviation 1.8 instead of 1.2 %), but none reaches two thirds of the change. One cloudy picture of 22 November 1978, which shows a tenth of the ground, reaches it by the second measure. That makes Test 2 UNCLEAR. |
| 4 | Band 6 rose by only 2 %, "unexplained". | Bad scan lines in the picture of 2 December. Without them band 6 rises by 10 %, like the others. This was an argument against the claim, and it is gone. |
| 5 | Snow was not ruled out. | The colours fit bright silt and not snow, on both December dates (Test 4). Weekly satellite snow charts show no snow around the patch in November and December 1976, but their squares are 190 km wide. The weather model ERA5 has 0.9 cm of new snow on 8 November and a thin rest of it until February, so this stays a small doubt. |
| 6 | An older change of the ground that shows only at low sun was not considered. | Landsat alone cannot rule it out: at equal sun, March against October, the pattern is weak (0.23 with an error of 0.20), and the pictures of three days before the test are clouded. The film of 20 November settles it. The light on the mountain slopes shows that it was taken with the sun 29 degrees high (`code/film_sun.py`), almost as high as in October (31) and not as low as in December (20 to 22), and the patch is there. This check was made after Test 8, so it does not count in the verdict. |
| 7 | The place is in conflict with the seismic positions, and the package does not say so clearly. | The centre lies 8 km from the bulletin position and 16 km from that of Gupta (1995), far outside his 95 % ellipse. The package turned this into a "corollary" that the catalogue is wrong. That does not follow. |
| 8 | How often nature makes such a patch was not asked. | This is the weakest point of the claim. In the deserts around, 2.9 % of all places change as much between two pictures at low sun, and a quarter of all windows of the size that was searched hold at least one such place (Test 5). In the weather model there is one windy day between the last picture without the patch and the film that shows it: 12 November 1976, five days before the test (`results/weather.json`). |
| 9 | Centre and circles were chosen after the change had been seen. | True and stated in the package. Tests 5 and 6 were made for this reason. |
| 10 | The date of Gupta's thesis is given as 1996. | The title page says February 1995. The library record says 1996. |
| 11 | Its brief for the blind check called the test of June 1974 a smaller one. | The package corrects this itself. It was about 1 megaton. No picture is affected. |

## B. Our own work

| No. | Point | What we did |
|---|---|---|
| 1 | The rule of Test 6 was bad. It allowed the patch on at most two dates besides December, and so punished a patch that lasts longer. | The result stays UNCLEAR, as the rule says. The blind session put the patch first, 1.1 km from C, and gave seven dates for it, all of them after the test. Judged by "only dates after the test", it would have passed. This does not count. |
| 2 | The first blind session was not fully blind. One line of the author's notes, loaded at its start, named Lop Nur and the year 1980. | Said in its report and here. It named no date of 1976. The note was made neutral before the later sessions. |
| 3 | The rate that Test 5 gives for the verdict helps the claim, because our own patch would not count as a lasting hit by it. | Found before Test 5 was run (Addendum 1). The stricter probability is always given next to the other, and the verdict needs both. |
| 4 | "The one other megaton test with pictures left none" is not quite right. | Gupta (1995) found the place of the test of 27 June 1973 by laying two Landsat pictures over each other. We see no wide bright patch there, but there was some trace. The number for this (m) stays as it was fixed. |
| 5 | The older KH-9 pictures are a poor "before". | Test 8 as written has a large error for this reason and is UNCLEAR. A second measure, chosen on other ground before the patch was measured, says that the patch was there on 20 November 1976 (0.53 with an error of 0.15). By our rule it may only count against the claim, so it does not raise the probability. |
| 6 | First try of the sun height in the film gave a low sun (16 degrees). | Wrong. The mountains lay up to 1.2 km off in our map of the film, far from the patch. With the heights and this shift taken into account, more than half of the brightness pattern of the slopes is explained, and the sun height is 29 degrees. The same method finds the known direction of the sun in six Landsat pictures within 3 degrees. |
| 7 | The film of 20 November is too bright in a strip about 3 km wide along its southern edge, and this edge runs through the patch. | Checked afterwards (`code/kh9_edge.py`, `figures/fig6_kh9.png`). With the strip left out step by step, up to 4 km, and with the usual brightness across the film removed, the patch is still there: 9.5 to 14.4 % against 9.1 to 10.2 % on 2 December on the same ground. So the strip did not make the patch, but the size of the change on 20 November is uncertain by some percent. |
| 8 | The key of the second blind look was lost when the computer restarted. | The pictures that the session had been shown are kept in its record. Each is, point for point, one part of one film frame, so the key could be recovered (`tools/check_strips.py`). The recovered key was published before the answer was read. |
| 9 | All blind sessions are the same AI model as the author of the programs. | They are blind to the finding, but they are not independent people. No human expert has checked this work. |
| 10 | The numbers for the chance that such a test leaves a mark (m) and for the place (P) are judgements. | They were fixed before the tests. The verdict file shows what happens when each one is changed. |
| 11 | We have not read chapter 6 of Gupta's thesis (pages 155 to 180). | It needs a login. Its table 6.4 lists the Landsat pictures before and after the test of 17 November 1976. The images used in the thesis do not include one of 1976. The idea to look at them was his, before us. |
