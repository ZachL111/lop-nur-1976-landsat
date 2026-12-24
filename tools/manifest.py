"""Checksums of every data file that the repository keeps.

    python tools/manifest.py            writes data/SHA256SUMS
    python tools/manifest.py --check    compares the files with it; exit code 1 if one differs, is missing or is not in the list

The originals, which are not in the repository, are listed with address, time, size and checksum in data/manifest/downloads.tsv and wide_files.tsv."""
import hashlib
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
DATA, SUMS = ROOT / "data", ROOT / "data" / "SHA256SUMS"


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def own_files():
    return sorted(p for p in DATA.rglob("*") if p.is_file() and "external" not in p.relative_to(DATA).parts and p != SUMS and not p.name.startswith("."))


def check():
    want = {name: h for h, name in (line.split(None, 1) for line in SUMS.read_text().splitlines())}
    have = {str(p.relative_to(DATA)): digest(p) for p in own_files()}
    return ([f"changed: {k}" for k in want if k in have and have[k] != want[k]] + [f"missing: {k}" for k in want if k not in have] + [f"not in the list: {k}" for k in have if k not in want])


if __name__ == "__main__":
    if "--check" in sys.argv:
        wrong = check()
        print("\n".join(wrong) if wrong else "all data files agree with data/SHA256SUMS")
        sys.exit(1 if wrong else 0)
    own = own_files()
    SUMS.write_text("".join(f"{digest(p)}  {p.relative_to(DATA)}\n" for p in own))
    print(len(own), "files in the repository")
