"""Fetch the Landsat files. Every file is entered in data/manifest/downloads.tsv (time, size, checksum, source) before it is used.

    python code/fetch.py key            bands 4 to 7 and metadata of 27 October and 2 December 1976, in both processings (Test 1)
    python code/fetch.py place          band 5 and metadata of all pictures that touch the patch (Tests 2 and 3)
    python code/fetch.py bands          bands 4, 6 and 7 of the usable pictures among them that show at least 45 % of the inner circle (Test 4)
    python code/fetch.py weather        ERA5 at the patch and station reports around it (Test 4)
    python code/fetch.py kh9            public previews of the KH-9 frames listed in data/manifest/kh9_frames.json (Test 8, Addendum 2)
    python code/fetch.py kh9b           those of data/manifest/kh9_frames2.json (Test 7, second part, Addendum 4)

Collection 2 comes from the copy on Microsoft Planetary Computer, which needs no account, only a public read key that anyone can ask for.
Collection 1 comes from Google's public Landsat bucket. Both are products of the US Geological Survey."""
import concurrent.futures as cf
import datetime as dt
import hashlib
import json
import pathlib
import sys
import threading
import time
import urllib.request

ROOT = pathlib.Path(__file__).resolve().parent.parent
EXT, MAN = ROOT / "data/external", ROOT / "data/manifest/downloads.tsv"
AGENT = {"User-Agent": "Mozilla/5.0"}
LOCK, KEY = threading.Lock(), {}


def get(url, tries=5):
    for i in range(tries):
        try:
            return urllib.request.urlopen(urllib.request.Request(url, headers=AGENT), timeout=120).read()
        except Exception as e:
            if i == tries - 1 or getattr(e, "code", 0) == 404:
                raise
            time.sleep(2 * (i + 1))


def read_key():
    with LOCK:
        if not KEY or time.time() - KEY["got"] > 1500:
            KEY.update(json.loads(get("https://planetarycomputer.microsoft.com/api/sas/v1/token/landsat-c2-l1")), got=time.time())
        return KEY["token"]


def save(url, name, signed):
    path = EXT / name
    if path.exists():
        return 0
    raw = get(url + ("?" + read_key() if signed else ""))
    path.parent.mkdir(parents=True, exist_ok=True)
    part = path.with_suffix(path.suffix + ".part")
    part.write_bytes(raw)
    part.rename(path)
    path.chmod(0o444)
    with LOCK:
        if not MAN.exists():
            MAN.write_text("fetched_utc\tfile\tbytes\tsha256\tsource\n")
        with open(MAN, "a") as f:
            f.write(f"{dt.datetime.now(dt.timezone.utc):%Y-%m-%dT%H:%M:%SZ}\t{name}\t{len(raw)}\t{hashlib.sha256(raw).hexdigest()}\t{url}\n")
    return len(raw)


def main(what):
    scenes = json.loads((ROOT / "data/manifest/scenes.json").read_text())
    jobs = []
    if what == "key":
        for s in scenes:
            if s["id"] in ("LM02_L1TP_151032_19761027_02_T2", "LM02_L1TP_151032_19761202_02_T2"):
                jobs += [(s["href"][k], f"c2/{s['href'][k].rsplit('/', 1)[1]}", True) for k in ("B4", "B5", "B6", "B7", "MTL")]
        for day in ("19761027", "19761202"):
            q = f"https://storage.googleapis.com/storage/v1/b/gcp-public-data-landsat/o?prefix=LM02/01/151/032/LM02_L1TP_151032_{day}_&maxResults=100"
            for o in json.loads(get(q))["items"]:
                n = o["name"].rsplit("/", 1)[1]
                if n.endswith(("_B4.TIF", "_B5.TIF", "_B6.TIF", "_B7.TIF", "_MTL.txt")):
                    jobs.append(("https://storage.googleapis.com/gcp-public-data-landsat/" + o["name"], f"c1/{n}", False))
    elif what == "place":
        for s in scenes:
            jobs += [(s["href"][k], f"c2/{s['href'][k].rsplit('/', 1)[1]}", True) for k in ("B5", "MTL")]
    elif what == "bands":                   # only usable pictures that show at least 45 % of the inner circle
        good = {x["id"] for x in json.loads((ROOT / "results/place.json").read_text())["scenes"] if x["usable"] and x["seen"] >= 0.45}
        for s in scenes:
            if s["id"] in good:
                jobs += [(s["href"][k], f"c2/{s['href'][k].rsplit('/', 1)[1]}", True) for k in ("B4", "B6", "B7")]
    elif what == "weather":
        q = "latitude=40.807&longitude=89.755&hourly=temperature_2m,dew_point_2m,precipitation,snowfall,snow_depth,wind_speed_10m,wind_gusts_10m,wind_direction_10m,cloud_cover&models=era5&timezone=GMT&wind_speed_unit=ms"
        for name, span in (("1976", "start_date=1976-10-01&end_date=1977-05-31"), ("1972", "start_date=1972-10-01&end_date=1973-07-31"), ("1978", "start_date=1978-10-01&end_date=1978-12-31")):
            jobs.append((f"https://archive-api.open-meteo.com/v1/archive?{q}&{span}", f"weather/era5_{name}.json", False))
        for st in "51463 51467 51495 51573 51656 51765 51777 51828 51886 52203 52418".split():
            jobs += [(f"https://www.ncei.noaa.gov/data/global-summary-of-the-day/access/{y}/{st}099999.csv", f"weather/gsod_{y}_{st}.csv", False) for y in (1973, 1976, 1977)]
    elif what in ("kh9", "kh9b"):
        for e, d in json.loads((ROOT / f"data/manifest/kh9_frames{'2' if what == 'kh9b' else ''}.json").read_text()).items():
            jobs.append((d["browse"], f"kh9/{e}.jpg", False))
    with cf.ThreadPoolExecutor(12) as pool:
        done = list(pool.map(lambda j: save(*j), jobs))
    print(f"{what}: {len(jobs)} files, {sum(d > 0 for d in done)} new, {sum(done) / 1e6:.0f} MB")


if __name__ == "__main__":
    main(sys.argv[1])
