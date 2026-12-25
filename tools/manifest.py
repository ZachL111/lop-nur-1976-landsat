"""Checksums of every file that the build takes as given: all of data/ and review/, and the results that need the originals.

    python tools/manifest.py            writes data/SHA256SUMS
    python tools/manifest.py --check    compares the files with it; exit code 1 if one differs, is missing or is not in the list

The paths in the list start at the top folder of the repository, so that  shasum -a 256 -c data/SHA256SUMS  works there too.
A file that is changed together with its line in the list is not noticed. For that there is the Git history.
The originals, which are not in the repository, are listed with address, time, size and checksum in data/manifest/downloads.tsv and wide_files.tsv."""
import hashlib
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
SUMS = ROOT / "data" / "SHA256SUMS"
# results that need the originals (2.7 GB, and 6 GB for the deserts around) and are taken as they are
KEPT = ["film_sun.json", "snow_points.json", "spot_film.json", "kh9_lineup.json", "kh9_lineup2.json", "kh9_november.json", "lookalikes_trials.csv"]


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def own_files():
    inside = [p for top in ("data", "review") for p in (ROOT / top).rglob("*") if p.is_file() and "external" not in p.relative_to(ROOT / top).parts and p != SUMS and not p.name.startswith(".")]
    return sorted(inside + [ROOT / "results" / n for n in KEPT])


def check():
    want = {name: h for h, name in (line.split(None, 1) for line in SUMS.read_text().splitlines())}
    have = {str(p.relative_to(ROOT)): digest(p) for p in own_files() if p.is_file()}
    return ([f"changed: {k}" for k in want if k in have and have[k] != want[k]] + [f"missing: {k}" for k in want if k not in have] + [f"not in the list: {k}" for k in have if k not in want])


if __name__ == "__main__":
    if "--check" in sys.argv:
        wrong = check()
        print("\n".join(wrong) if wrong else "all files agree with data/SHA256SUMS")
        sys.exit(1 if wrong else 0)
    own = own_files()
    SUMS.write_text("".join(f"{digest(p)}  {p.relative_to(ROOT)}\n" for p in own))
    print(len(own), "files in the list")
