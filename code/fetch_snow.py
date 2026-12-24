"""Snow on the ground at the patch and its neighbours in ERA5 (public ARCO copy on Google Cloud), one value a day at 04 UTC.   Writes data/derived/era5_snow_1976.csv
Needs xarray, zarr and gcsfs, which the rest of the work does not need; the small result is kept in the repository."""
import concurrent.futures as cf
import csv
import warnings

import numpy as np
import xarray as xr

import mss

warnings.filterwarnings("ignore")
OUT = mss.ROOT / "data/derived/era5_snow_1976.csv"


def main():
    d = xr.open_zarr("gs://gcp-public-data-arco-era5/ar/full_37-1h-0p25deg-chunk-1.zarr-v3", chunks=None, storage_options=dict(token="anon"))
    q = d[["snow_depth", "2m_temperature"]].sel(latitude=[41.0, 40.75, 40.5], longitude=[89.5, 89.75, 90.0])
    days = np.arange("1976-10-25", "1977-04-08", dtype="datetime64[D]")

    def one(day):
        s = q.sel(time=np.datetime64(f"{day}T04")).load()
        a = 1000 * s["snow_depth"].values
        return [str(day), round(float(a[1, 1]), 3), round(float(a.min()), 3), round(float(a.max()), 3), round(float(s["2m_temperature"].values[1, 1]) - 273.15, 1)]

    with cf.ThreadPoolExecutor(12) as pool:
        rows = list(pool.map(one, days))
    with open(OUT, "w", newline="") as f:
        csv.writer(f).writerows([["day_04utc", "snow_mm_water_at_40.75N_89.75E", "lowest_of_9_points", "highest_of_9_points", "temperature_c"], *rows])
    print(len(rows), "days")


if __name__ == "__main__":
    main()
