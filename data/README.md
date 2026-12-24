# Data

Everything that the one-command build needs is in this folder (45 MB). The originals are not in the repository. They are listed with their address, size and checksum, and the programs that fetched them are in `code/`. All of them are free, and none needs an account.

| Place | What it is |
|---|---|
| `derived/` | Small exact cut-outs of the originals and grids made from them, written by the programs named below |
| `manifest/` | `downloads.tsv` lists every original file: address, size, SHA-256 and the time it was saved. `wide_files.tsv` does the same for the 705 pictures of Test 5. `scenes.json` and `wide.json` are the lists of Landsat pictures from the catalogue. `kh9_frames.json`, `kh9_frames2.json` and `kh9_1212_operation951.json` are entries of the film catalogue. `opened.csv` says when the data of each test were first opened, `github_pushes.csv` when GitHub received each push, up to the last one before the list was made |
| `manual_points.json` | Known places on the range, typed in by hand, each with its source |
| `seismic_positions.csv` | Positions of the air tests from the seismic network, typed in by hand, each with its source |
| `external/` | Not in the repository. The download programs put the originals here |
| `SHA256SUMS` | Checksums of every file in this folder. `python tools/manifest.py --check` compares them |

## Where the data come from

| Data | Archive | Fetched by | Small files made from it |
|---|---|---|---|
| Landsat 1 to 3 MSS, Collection 2 Level-1, all 106 pictures that touch the patch | US Geological Survey, copy on Microsoft Planetary Computer | `code/fetch.py` | `derived/place/` (red light at 120 m, one file for each picture), `derived/window/` (bands 4 to 7 of three pictures at 60 m, unchanged points), `derived/test4_controls.json`, `derived/veil_controls.json` |
| Landsat 2 MSS, Collection 1, two pictures | US Geological Survey, copy in Google's public Landsat bucket | `code/fetch.py` | `derived/window/` |
| Landsat MSS, 705 pictures of the deserts around | as the first row | `code/lookalikes.py` | the trials, in `results/lookalikes_trials.csv`, and `derived/even_ground.npz` (by `code/even_ground.py`) |
| KH-9 film, public previews | US Geological Survey, EarthExplorer | `code/kh9.py`, `code/kh9_marks.py` | `derived/kh9_change.npz`, `derived/kh9_places.json`, `derived/kh9_sizes.json`, `derived/target.npz`, and the strips in `review/kh9_strips/` |
| ERA5, hour by hour at the patch | Open-Meteo archive | `code/fetch.py` | `derived/weather/era5_1976.json` |
| ERA5, snow on the ground | ARCO-ERA5, public copy on Google Cloud | `code/fetch_snow.py` | `derived/era5_snow_1976.csv` |
| Daily reports of 11 stations (GSOD) | NOAA NCEI | `code/fetch.py` | `derived/weather/stations.csv` |
| Two rain gauges (GHCN-Daily) | NOAA NCEI | by hand, then `code/keep.py gauges` | `derived/weather/rain_gauges.csv` |
| Weekly snow charts | NOAA NCEI, made at Rutgers University | `code/snow_charts.py` | `derived/weather/snow_charts.csv` |
| Copernicus height model, 30 m, four tiles | ESA, open bucket on AWS | `code/film_sun.py` | none, only the height of the sun in `results/film_sun.json` |
| Seismic bulletin, event 706045 | International Seismological Centre | by hand | `derived/isc_event_706045.txt` |

`code/keep.py` cuts the windows, the weather and the pictures of the target. In `derived/window/` every point has the value of the original file. Results that need the full originals are kept in `results/` as they are: `film_sun.json`, `snow_points.json`, `kh9_lineup.json`, `kh9_lineup2.json`, `kh9_november.json` and `lookalikes_trials.csv`.

## Terms and credits

- **Landsat and KH-9** pictures are in the public domain. Credit: US Geological Survey.
- **ERA5.** `era5_1976.json`, `era5_snow_1976.csv` and the results in `results/weather.json` contain modified Copernicus Climate Change Service information, 2026. Neither the European Commission nor ECMWF is responsible for any use that may be made of the Copernicus information or data it contains. The hourly values come from Open-Meteo.com (CC BY 4.0).
- **Station reports.** GSOD and GHCN-Daily are free to use. Part of the reports from outside the United States were exchanged under Resolution 40 of the World Meteorological Organization and may not be passed on for commercial use. We keep only the days that we used.
- **Snow charts.** NOAA Climate Data Record of Northern Hemisphere Snow Cover Extent (Robinson, Estilow and NOAA CDR Program, 2012), free to use with citation.
- **Copernicus height model.** Produced using Copernicus WorldDEM-30 © DLR e.V. 2010-2014 and © Airbus Defence and Space GmbH 2014-2018 provided under COPERNICUS by the European Union and ESA; all rights reserved. The organisations in charge of the Copernicus programme by law or by delegation do not incur any liability for any use of the Copernicus WorldDEM-30.
- **Seismic bulletin.** International Seismological Centre, ISC Bulletin, https://doi.org/10.31905/D808B830.
