# Data

The one-command build works from the files in this folder (about 45 MB), in `review/`, and from seven results in `results/` that are taken as they are. The originals are not in the repository. They are listed with their address, size and checksum, and the programs that fetched them are in `code/`. All of them are free, and none needs an account.

| Place | What it is |
|---|---|
| `derived/` | Small exact cut-outs of the originals and grids made from them, written by the programs named below |
| `manifest/` | `downloads.tsv` lists every original file: address, size, SHA-256 and the time it was saved. `wide_files.tsv` does the same for the 705 pictures of Test 5. `scenes.json` and `wide.json` are the lists of Landsat pictures from the catalogue. `kh9_frames.json`, `kh9_frames2.json` and `kh9_1212_operation951.json` are entries of the film catalogue. `opened.csv` says when the data of each test were first opened, `github_pushes.csv` when GitHub received each push, up to the last one before the list was made |
| `manual_points.json` | Known places on the range, typed in by hand, each with its source |
| `seismic_positions.csv` | Positions of the air tests from the seismic network, typed in by hand, each with its source |
| `external/` | Not in the repository. The download programs put the originals here |
| `SHA256SUMS` | Checksums of every file in `data/` and `review/`, without this list itself, and of the seven kept results. `python tools/manifest.py --check` compares them |

## What the build starts from

The build repeats only the last part of the work. What it starts from is different for each test. A mistake in the steps before that point cannot be found by the build.

| Test | Starts from | Not repeated |
|---|---|---|
| 1. The change in the original files | `derived/window/`: every point of the window with the value of the original file, bands 4 to 7 | nothing but the cutting |
| 2 and 3. Other dates | `derived/place/`: 106 pictures, already cleaned of bad lines, averaged to 120 m and shifted into place | cleaning, averaging and shifting |
| 4. Snow | `derived/window/` for the three pictures; `derived/test4_controls.json` holds finished changes of the control dates | the changes of the control dates |
| 5. Natural patches | `results/lookalikes_trials.csv`, a finished list of all places with their changes | reading and measuring 705 pictures, about 6 GB |
| Pretended targets, roundness | `derived/targets.npz`, finished contrasts, and `derived/round.csv`, finished fits | the same 705 pictures |
| 6. Blind look | `review/blind_answer.json` and `review/blind_key.json` | the look itself |
| 7. Place of the test | `manual_points.json`, `seismic_positions.csv`, `review/` | reading of the sources by eye |
| 8. Film of 20 November 1976 | `derived/kh9_change.npz`, a finished change map, `derived/kh9_blocks.npz`, the same in blocks of 1 km at the patch and at 28 other places, and `derived/kh9_places.json`, finished values there | lining up the film with Landsat, and its brightness |
| Wind, snow in the model | `derived/weather/`, `derived/era5_snow_1976.csv` | nothing but the choice of days and columns |

The originals are about 2.7 GB, and about 6 GB more for Test 5.

Seven results need the originals and are kept in `results/` as they are: `film_sun.json`, `snow_points.json`, `spot_film.json`, `kh9_lineup.json`, `kh9_lineup2.json`, `kh9_november.json` and `lookalikes_trials.csv`.

## Where the data come from

| Data | Archive | Fetched by | Small files made from it |
|---|---|---|---|
| Landsat 1 to 3 MSS, Collection 2 Level-1, all 106 pictures that touch the patch | US Geological Survey, copy on Microsoft Planetary Computer | `code/fetch.py` | `derived/place/` (red light at 120 m, one file for each picture), `derived/window/` (bands 4 to 7 of three pictures at 60 m, unchanged points), `derived/test4_controls.json`, `derived/veil_controls.json` |
| Landsat 2 MSS, Collection 1, two pictures | US Geological Survey, copy in Google's public Landsat bucket | `code/fetch.py` | `derived/window/` |
| Landsat MSS, 705 pictures of the deserts around | as the first row | `code/lookalikes.py` | the trials, in `results/lookalikes_trials.csv`; `derived/targets.npz` and `derived/round.csv` (by `code/targets.py`); `derived/even_ground.npz` (by `code/even_ground.py`) |
| KH-9 film, public previews | US Geological Survey, EarthExplorer | `code/kh9.py`, `code/kh9_marks.py` | `derived/kh9_change.npz`, `derived/kh9_blocks.npz`, `derived/kh9_places.json`, `derived/kh9_sizes.json`, `derived/target.npz`, and the strips in `review/kh9_strips/` |
| ERA5, hour by hour at the patch, October 1976 to May 1977 | Open-Meteo archive | `code/fetch.py` | `derived/weather/era5_1976.json` |
| ERA5, hour by hour at the patch, October 1972 to July 1973 | Open-Meteo archive | `code/fetch.py` | `derived/weather/era5_1972.json`. The hours of October to December 1978 were fetched with it, and nobody has used them |
| ERA5, snow on the ground | ARCO-ERA5, public copy on Google Cloud | `code/fetch_snow.py` | `derived/era5_snow_1976.csv` |
| Daily reports of 11 stations (GSOD) | NOAA NCEI | `code/fetch.py` | `derived/weather/stations.csv` |
| Two rain gauges (GHCN-Daily) | NOAA NCEI | by hand, then `code/keep.py gauges` | `derived/weather/rain_gauges.csv` |
| Weekly snow charts | NOAA NCEI, made at Rutgers University | `code/snow_charts.py` | `derived/weather/snow_charts.csv` |
| Copernicus height model, 30 m, four tiles | ESA, open bucket on AWS | `code/film_sun.py` | none, only the height of the sun in `results/film_sun.json` |
| Seismic bulletin, event 706045 | International Seismological Centre | by hand | `derived/isc_event_706045.txt` |

`code/keep.py` cuts the windows, the weather and the pictures of the target. In `derived/window/` every point has the value of the original file.

## Terms and credits

- **Landsat and KH-9** pictures are in the public domain. Credit: US Geological Survey.
- **ERA5.** `era5_1972.json`, `era5_1976.json`, `era5_snow_1976.csv` and the results in `results/weather.json` contain modified Copernicus Climate Change Service information, 2026. Neither the European Commission nor ECMWF is responsible for any use that may be made of the Copernicus information or data it contains. The hourly values come from Open-Meteo.com (CC BY 4.0).
- **Station reports.** GSOD and GHCN-Daily are free to use. Part of the reports from outside the United States were exchanged under Resolution 40 of the World Meteorological Organization and may not be passed on for commercial use. We keep only the days that we used.
- **Snow charts.** NOAA Climate Data Record of Northern Hemisphere Snow Cover Extent (Robinson, Estilow and NOAA CDR Program, 2012), free to use with citation.
- **Copernicus height model.** Produced using Copernicus WorldDEM-30 © DLR e.V. 2010-2014 and © Airbus Defence and Space GmbH 2014-2018 provided under COPERNICUS by the European Union and ESA; all rights reserved. The organisations in charge of the Copernicus programme by law or by delegation do not incur any liability for any use of the Copernicus WorldDEM-30.
- **Seismic bulletin.** International Seismological Centre (2026), On-line Bulletin, https://doi.org/10.31905/D808B830. For the bulletin of 1964 to 1979 the Centre also asks for Storchak and others (2017), Geoscience Letters 4, 32, https://doi.org/10.1186/s40562-017-0098-z, and for its way of computing positions Bondár and Storchak (2011), Geophysical Journal International 186, 1220 to 1244, https://doi.org/10.1111/j.1365-246X.2011.05107.x (http://www.isc.ac.uk/iscbulletin/citing.php, read on 25 December 2026). For the list of reference events it asks for International Seismological Centre, IASPEI Reference Event (GT) List, https://doi.org/10.31905/32NSJF7V, and Bondár and McLaughlin (2009), Seismological Research Letters 80, 465 to 472. We have not read these papers.
