# Data

All sources were read in December 2026. The tables are plain CSV files, the other files are NumPy
archives. Kilometres are counted from the point C at 40.8070 N, 89.7551 E, which lies at 732,394 m
east and 4,520,991 m north in UTM zone 45 (EPSG:32645). In every image the first row is the
northernmost and the first column the westernmost. A factor is a brightness divided by the one
before, and an empty field means that there is no value.

## Images of the place

| File | Contents |
|---|---|
| `images_1976.npz` | 14 images of Landsat 2 with every value as in the original file: 27 October, 2 December and 21 December 1976 in bands 4 to 7, named by date and band, and band 5 of the first two in the older processing (`_older`). 1,250 rows by 1,333 columns of 60 m, from 48.424 km west to 31.556 km east and from 35.001 km south to 39.999 km north of C |
| `pictures.npz` | 73 images in red light (band 5), named by date, path and row: the 68 usable ones, that of 27 October 1976 to which all are matched, and four of 14 and 15 November 1976 that cannot be used. Bad scan lines are taken out, and the image is averaged to 120 m and moved into place. 625 rows by 666 columns of the same area. The number is four times the brightness step, and 0 means that nothing was seen |
| `pictures.csv` | All 106 images of Landsat 1 to 3 that touch the patch: name in the catalogue, time, height of the sun, whether the image is usable and why not, the shift in points of 120 m, and how clearly the shift stands out |
| `film_1976-11-20.npz` | The film of 20 November 1976 on points of 240 m, 205 rows by 342 columns: its change against older film and against Landsat of 27 October, both in brightness steps of Landsat, and on the same ground the change in the Landsat image of 2 December (`december`) and the brightness of 27 October (`october`) |
| `film_blocks.npz` | The film in blocks of 0.96 km, 50 by 50, at the patch (`km_0`) and at 28 other places along the film. In each the first map is the change in the film and the second the pattern of 2 December |
| `natural_maps.npz` | Maps of the deserts for the 135 pairs of images in `natural_pairs.csv`, with points 2 km apart: the change of a circle of 10 km around each point against its ring, in units of 1/10,000. The number -32768 marks places that cannot carry a patch or were not clear |

## Tables

Where no other source is named, the values were measured in the images of Landsat and KH-9.

| File | Rows | Contents |
|---|---:|---|
| `reflectance.csv` | 4 | Gain and offset from brightness to reflectance on 27 October 1976 for bands 4 to 7 and the height of the sun, from the metadata of the Landsat file, and the reflectance of snow that the rules assumed |
| `colour_controls.csv` | 46 | Changes in four bands on the control dates, as reflectance: 12 dates for the test of 2 December, 13 for that of 21 December, and 21 for the comparison with haze (`veil`) |
| `strength_by_date.csv` | 41 | Strength and error for every date, as in Figure 3, with the clear share of the ground within 12 km of C. The program computes this table again |
| `film_by_distance.csv` | 12 | Mean factors by distance from C, as in Figure 4. Computed again as well |
| `film_places.csv` | 28 | Strength of the pattern at the other places of the film, by both measures |
| `film_pairs.csv` | 6 | Strength of the pattern between pairs of older film frames |
| `film_marks.csv` | 2 | The spot that two AI sessions marked in the film of 11 September 1976, and how sure they were |
| `natural_changes.csv.gz` | 10,460 | Test 5: the factor at every place of the net of 10 km, the pair of images and the window of 80 by 75 km, and whether a rise is still there in the next clear image |
| `natural_pairs.csv` | 135 | The pairs of images, the cloud number of the catalogue for each image in hundredths, the place of their maps in UTM coordinates, and whether the test of 1976 lies between them |
| `natural_rises_by_eye.csv` | 48 | What one AI session saw in 48 of the 304 rises, see the notes below |
| `natural_shapes.csv` | 291 | How round the rises are: the share of the change map that a flat disc explains. The window `the patch` is the patch itself |
| `places.csv` | 16 | The target, places of tests, and positions from earthquake stations with their error areas (half axes, direction, and in how many of 100 cases the area should hold the true place), each with its source |
| `look_without_dates.csv` | 8 | The areas that a session named for Test 6, with the dates that it gave |
| `weather_model.csv.gz` | 13,128 | ERA5 at the patch for every hour from October 1972 to July 1973 and from October 1976 to May 1977: temperature, wind at 10 m and gusts |
| `snow_model.csv` | 165 | ERA5: snow on the ground at the patch at 04:00 UTC, in mm of water |
| `weather_stations.csv` | 275 | Global Surface Summary of the Day: strongest wind of the day at 11 stations from 27 October to 20 November 1976 |
| `rain_gauges.csv` | 112 | Rain and snow at the two nearest gauges from 27 October to 21 December 1976: the amount in the Global Historical Climatology Network Daily (`water_mm`), and the amount and the sign for rain or snow in the Global Surface Summary of the Day (`summary_`) |
| `order_of_events.csv` | 10 | For every test the time on 24 December 2026 when its rules reached GitHub, when its data were opened and when the result was committed. The first is GitHub's own record, the second our own list, and the third from the history of the repository |
| `from_the_record.csv` | 19 | Numbers of the paper that cannot be computed from this package, and where they are found. The file names are those of the working record in commit [1660b2e](https://github.com/ZachL111/lop-nur-1976-landsat/tree/1660b2ef67f6e899468ea0358fecd753a93b7415) |

## Steps before these files

The program starts from the files above and cannot find a mistake in the steps before them. These
steps need the original files, about 8.5 GB, and the programs in commit
[1660b2e](https://github.com/ZachL111/lop-nur-1976-landsat/tree/1660b2ef67f6e899468ea0358fecd753a93b7415)
of this repository. Its lists `data/manifest/downloads.tsv` and `wide_files.tsv` give the address,
size and checksum of every original file.

| Files | Steps that cannot be repeated from this package |
|---|---|
| `images_1976.npz` | Only the cutting |
| `pictures.npz`, `pictures.csv` | Taking out bad scan lines, averaging, finding the shift and choosing the usable images |
| `colour_controls.csv` | Measuring the four bands on the control dates |
| `film_1976-11-20.npz`, `film_blocks.npz`, `film_places.csv`, `film_pairs.csv` | Lining up the film with Landsat, matching its brightness, and measuring at the other places and between the older frames |
| `natural_*` | Choosing the ground that can carry a patch, measuring 705 images of the deserts, about 6 GB, and fitting the discs |
| `film_marks.csv`, `look_without_dates.csv`, `natural_rises_by_eye.csv` | The looks themselves |
| `places.csv` | Reading the sources |
| `weather_*`, `snow_model.csv`, `rain_gauges.csv` | Only the choice of days and columns |
| `from_the_record.csv` | Everything behind the number |

## Notes that the paper leaves out

The program checks the measured numbers in these notes:

- **Bad scan lines.** The factor of 0.954, the lowest on a control date, comes from bad scan lines that our
  filter left in. The date is 26 November 1972. Without the points that differ from the image of October
  1976 by more than a quarter it is 1.00. The next lowest factor is 0.964. The same lines make the largest
  rise between the other pairs of images in Section 6.1, 0.038. Without this pair it is 0.032.
- **22 November 1978.** Thin cloud and its shadows lie on the whole strip of ground in this image, so its
  strength changes from part to part. More than 8 km west of C it is 0.08, in the next two parts of 8 km
  each 0.73 and 1.06, and further east 1.62. In the three other images no part has more than 0.72. The difference
  in Section 4.1 is the root mean square over blocks of 1 km, against the mean of the other images. A
  difference that is the same everywhere does not count.
- **Wind.** The sentence on 15 other pairs of images in Section 6.1 leaves out the pairs for which this folder
  has no weather. From 11 to 28 September 1973 the factor rose by 0.060, and from 17 September 1977 to
  13 November 1978 by 0.062. The ground did not change that much. The images come from neighbouring orbits
  and show different parts of the circle, and that of 28 September 1973 has many bad scan lines. On the
  ground that both images show, without the points that differ by more than a quarter, the rises are 0.004
  and 0.029. The sentence also leaves out successive days. From 2 to 3 March 1977, on neighbouring
  orbits, it rose by 0.05. That is the error of a single date and hardly a change of the ground.
- **Low sun.** On the five control dates with the sun below 30 degrees the mean factor is 0.994. So the low
  sun raises the strengths of these dates, but not their factors.
- **Natural rises by eye.** After the verdict 48 of the 304 rises were drawn with NumPy, as the first 48 of
  `default_rng(19761117).permutation(304)`, counted in the order of `natural_changes.csv.gz`. One AI session
  looked at both images of each without the cloud number of the catalogue, and then a second time at the
  doubtful ones. 15 of them come from the 35 clear pairs, and 14 of these hold cloud, haze or a shadow all the
  same. 3 rises are plainly a change of the ground, 3 come from snow on mountains nearby, and 8 stay unclear.
  So the catalogue overlooks thin cloud, and the count in the clear pairs is still too high.

These are not checked by the program:

- **Rain on 30 November 1976.** The summary has 7.9 mm at Tikanlik, the other file has nothing. The
  [raw reports](https://noaa-global-hourly-pds.s3.amazonaws.com/1976/51765099999.csv) of the station give 8 mm
  once. But all six of that day have a clear or almost clear sky, a visibility of 40 km and no sign of rain or
  snow. So the amount is probably a coding error. By the raw reports the light rain is a slight shower at
  Ruoqiang on 8 November and drizzle or snow grains at Tikanlik on 15 November.
- **Dust.** The raw reports from 27 October to 2 December 1976 have dust in the air on 2 days at Tikanlik and
  on 8 at [Ruoqiang](https://noaa-global-hourly-pds.s3.amazonaws.com/1976/51777099999.csv). The only dust
  storm among them was at Ruoqiang on 30 November, when the film had probably shown the patch already. From
  March to May 1976 both stations report raised dust or a storm on 5 to 15 days a month.
- **Height of the sun in the film.** A first try gave 16 degrees and not 29, because the mountains lay up to
  1.2 km off in our map of the film, far from the patch.
- **Two ideas that gave nothing.** Dark ground gained more than bright ground, as under thin dust, but on the
  control dates too. And no tail of the patch in the direction of the wind stands out.
- **How far a bomb can miss.** That of June 1967 missed the target by 65 or 315 m, depending on the source
  ([one](https://thebulletin.org/2024/04/the-short-march-to-chinas-hydrogen-bomb/),
  [two](https://news.china.com/domestic/945/20251207/49052323.html)).
- **The place for 1966.** The cable of 21 August 1970 gives the position and names no test. Wikipedia lists the
  tower test of 28 December 1966 at 0.24 km from it.
- **What could settle the question.** A full scan of the film frame D3C1212-400951F009 costs 30 dollars. Ten
  earthquake stations in Central Asia have records of this test that were digitised
  ([report](https://www.ldeo.columbia.edu/~richards/my_papers/AFRL-RV-PS-TR-2015-0089.pdf), page 89). And a
  sharper count of natural patches would need rules fixed in advance and new images.

## The images in `../figures/`

All change maps use one scale of colours, from a factor of 0.8 (dark blue) over 1 (white) to 1.2
(brown). The numbers in the paper come from the files above and not from these images.

| Image | How it was made |
|---|---|
| `image_1976-10-27.jpg`, `image_1976-12-02.jpg` | Bands 7, 5 and 4 of `images_1976.npz` as red, green and blue. The later image is matched to the earlier one on the ground more than 22 km from C, and both have the same stretch. Bad scan lines and single bad points are filled from the points around them |
| `change_1976-12-02.png`, `places_background.png` | Change from 27 October to 2 December in `pictures.npz`, smoothed over 0.12 and 0.19 km. The second is paler |
| `other_dates.png` | Mean of the images of a day against the median of the control images of all other days, in points of 240 m |
| `film_1976-11-20.png`, `film_ground_1976-12-02.png` | The maps in `film_1976-11-20.npz`, as means of 5 by 5 points |
| `target_1976-09-11.png`, `target_1977-09-16.png` | Cut from the small public versions of KH-9 film, 4 by 4 km. The film itself is not in this folder |
| `patch.png` | Figure 1 of the paper, for the page of the repository |

## Sources and terms

- **Landsat 1 to 3**, multispectral scanner, Level-1, from the US Geological Survey. The present files
  (Collection 2) came by way of the
  [Microsoft Planetary Computer](https://planetarycomputer.microsoft.com/dataset/landsat-c2-l1), the
  two older ones (Collection 1) from
  [Google Cloud](https://cloud.google.com/storage/docs/public-datasets/landsat). Public domain.
- **KH-9 film**, small public versions, from the US Geological Survey,
  [Declassified Satellite Imagery 3](https://doi.org/10.5066/F7WD3Z10). The frame of 20 November 1976
  is D3C1212-400951F009. The images of the target are from the frames D3C1212-300532 (11 September
  1976) and D3C1213-300528 (16 September 1977). Public domain.
- **ERA5** by way of [Open-Meteo](https://open-meteo.com/),
  [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), and of the public copy of Google
  Research. The files `weather_model.csv.gz` and `snow_model.csv` contain modified Copernicus Climate
  Change Service information, 2026. Neither the European Commission nor ECMWF is responsible for any
  use that may be made of the Copernicus information or data it contains.
- **Weather stations and rain gauges** from the
  [Global Surface Summary of the Day](https://www.ncei.noaa.gov/access/metadata/landing-page/bin/iso?id=gov.noaa.ncdc:C00516)
  and the [Global Historical Climatology Network Daily](https://doi.org/10.7289/V5D21VHZ) of the
  National Centers for Environmental Information. Free to use. A part of the reports from outside the
  United States was exchanged under Resolution 40 of the World Meteorological Organization and may not
  be passed on for commercial use.
- **Height of the sun in the film:** measured with the Copernicus height model. Produced using
  Copernicus WorldDEM-30, copyright DLR e.V. 2010-2014 and Airbus Defence and Space GmbH 2014-2018,
  provided under COPERNICUS by the European Union and ESA; all rights reserved. The organisations in
  charge of the Copernicus programme by law or by delegation do not incur any liability for any use
  of the Copernicus WorldDEM-30.
- **Positions from earthquake stations:** Gupta (1995), see the paper, and International
  Seismological Centre (2026), [On-line Bulletin](https://doi.org/10.31905/D808B830), event 706045. The
  Centre also asks for these references, which we have not read: Storchak and others (2017),
  Geoscience Letters 4, 32, [doi:10.1186/s40562-017-0098-z](https://doi.org/10.1186/s40562-017-0098-z);
  Bondar and Storchak (2011), Geophysical Journal International 186, 1220 to 1244,
  [doi:10.1111/j.1365-246X.2011.05107.x](https://doi.org/10.1111/j.1365-246X.2011.05107.x); for the list
  of reference events the [IASPEI Reference Event List](https://doi.org/10.31905/32NSJF7V) and Bondar and
  McLaughlin (2009), Seismological Research Letters 80, 465 to 472.
- **Target and places of tests:** Zhang (2026), Gupta (1995), Gupta and Rich (1996) and cables in the
  reading room of the CIA. The references are in the paper, and `places.csv` says which place is from which
  source.
