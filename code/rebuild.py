"""Work out the results again from the files kept in data/, review/ and results/, then the figures, the README and the paper, and check them. Started by rebuild.sh.

The exit code is 0 only if
  every file that is taken as given (data/, review/ and the kept results) has the checksum it had when the work was done,
  every program ends without an error,
  every rebuilt result agrees with the one kept in the repository (numbers to one part in a million),
  the README is the one that the results give,
  the rules in PREDICTIONS.md have only grown, and were on GitHub before the data were opened (this needs the Git history),
  and the number check finds no mismatch between the paper and the results.
What it starts from:
  Tests 1 and 4                      unchanged points cut out of the original pictures (data/derived/window); the control dates of Test 4 are finished changes
  Tests 2, 3 and 6                   pictures that are already cleaned, averaged to 120 m and shifted into place (data/derived/place)
  Test 5 and the pretended targets   finished lists of trials (results/lookalikes_trials.csv, data/derived/targets.npz)
  Test 8                             a finished change map of the film, and finished maps and values of 28 other places
So a mistake in these first steps is not found here. The programs for them are in code/, but they need the originals: 2.7 GB, and 6 GB more for Test 5.
Seven results need the originals too and are taken as they are kept; they are named at the end.
What a rebuild does not see: a change in the words of REVIEW.md and DECISIONS.md, a wrong figure, and a file that was changed together with its checksum.
"""
import concurrent.futures as cf
import csv
import io
import json
import math
import os
import pathlib
import subprocess
import sys
import time

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import manifest  # noqa: E402

RES = ROOT / "results"
CLOSE = 1e-6
KEPT = manifest.KEPT
# steps of one stage do not depend on each other: name, program, what it needs besides the data
STAGES = [
    [("Test 1, original files", ["code/test1_files.py"], None), ("Tests 2 and 3, all other dates", ["code/place.py", "measure"], None), ("Test 5, how often nature does it", ["code/lookalikes.py", "result"], None),
     ("blind look at the film", ["code/kh9.py", "judge"], None), ("blind look at pairs of the film", ["code/kh9_marks.py", "judge"], None), ("weekly snow charts", ["code/snow_charts.py"], None),
     ("seismic positions", ["code/seismic.py"], None), ("edge of the film", ["code/kh9_edge.py"], None)],
    [("Test 4, snow or frost", ["code/test4_snow.py"], None), ("Test 6, blind look", ["code/blind_look.py", "judge"], None), ("shape of the patch later", ["code/tail.py"], None), ("Test 8, film of 20 November", ["code/test8_kh9.py", "finish"], None),
     ("Test 7, records", ["code/test7.py"], None), ("weather", ["code/weather.py"], None)],
    [("odds and verdict", ["code/verdict.py"], None), ("thin cloud", ["code/veil.py"], None), ("checks after the reviews", ["code/after.py"], None), ("pretended targets", ["code/targets.py", "result"], None)],
    [("numbers for the text", ["code/summary.py"], None), ("order of rules and data", ["tools/timeline.py"], "git")],
    [("figures", ["code/figures.py"], None), ("README", ["code/report.py"], None)],
    [("paper", ["code/paper.py"], None)],
    [("number check", ["tools/check_numbers.py"], None)],
]


def git(*a):
    return subprocess.run(["git", *a], cwd=ROOT, capture_output=True)


def full_history():
    """The order of rules and data can only be checked in a clone with its whole history, not in a ZIP file."""
    return git("cat-file", "-e", "14bbd72^{commit}").returncode == 0 and git("cat-file", "-e", "fb7522c^{commit}").returncode == 0


def step(s):
    name, cmd, need = s
    if need == "git" and not full_history():
        return name, None, 0.0, "left out, the Git history is not here; the file in the repository is used"
    t = time.time()
    env = {**os.environ, "OPENBLAS_NUM_THREADS": "2", "OMP_NUM_THREADS": "2", "VECLIB_MAXIMUM_THREADS": "2"}
    r = subprocess.run([sys.executable, "-W", "ignore", *cmd], cwd=ROOT, capture_output=True, text=True, env=env)
    return name, r.returncode, time.time() - t, r.stdout + r.stderr


def flat(name, text):
    """Every value of a result file with its place in the file."""
    out = {}

    def walk(x, at):
        if isinstance(x, dict):
            for k, v in x.items():
                walk(v, f"{at}/{k}")
        elif isinstance(x, list):
            for i, v in enumerate(x):
                walk(v, f"{at}/{i}")
        else:
            out[at] = x
    if name.endswith(".json"):
        walk(json.loads(text), "")
    else:
        for i, row in enumerate(csv.reader(io.StringIO(text))):
            for j, v in enumerate(row):
                try:
                    out[f"/{i}/{j}"] = float(v)
                except ValueError:
                    out[f"/{i}/{j}"] = v
    return out


def text_before(n):
    """A file as it is kept in the repository: from the last commit if Git is there, else as it lies on the disk before the rebuild."""
    r = git("show", f"HEAD:{n}")
    return r.stdout.decode() if r.returncode == 0 else (ROOT / n).read_text()


def number(x):
    return isinstance(x, (int, float)) and not isinstance(x, bool)


def compare(before):
    """Compare each value with the kept one. Returns the number of values and a list of differences."""
    n, wrong = 0, []
    for name, old in before.items():
        new = flat(name, (ROOT / name).read_text())
        for at in sorted(set(old) | set(new)):
            n += 1
            a, b = old.get(at, "missing"), new.get(at, "missing")
            if number(a) and number(b):
                same = a == b or (math.isnan(a) and math.isnan(b)) or abs(a - b) <= CLOSE * max(abs(a), abs(b)) or abs(a - b) < 1e-9
            else:
                same = a == b
            if not same:
                wrong.append(f"{name}{at}: {a} in the repository, {b} now")
    return n, wrong


def main():
    t, code = time.time(), 0
    bad = manifest.check()
    print("checksums of data/, review/ and the kept results:", "all good" if not bad else "WRONG\n  " + "\n  ".join(bad), flush=True)
    if bad:
        return 1
    names = sorted(str(p.relative_to(ROOT)) for p in RES.rglob("*") if p.suffix in (".json", ".csv") and p.name not in KEPT)
    before, readme = {n: flat(n, text_before(n)) for n in names}, text_before("README.md")
    for stage in STAGES:
        with cf.ThreadPoolExecutor(4) as ex:
            for name, rc, sec, text in ex.map(step, stage):
                if rc is None:
                    print(f"     --  {name}: {text}", flush=True)
                    continue
                print(f"{sec:5.0f} s  {name}: {'done' if rc == 0 else 'FAILED'}", flush=True)
                if rc or name in ("number check", "order of rules and data"):
                    print("         " + text[-3000:].strip().replace("\n", "\n         "), flush=True)
                code = code or (1 if rc else 0)
        if code:
            break
    if not code:
        n, wrong = compare(before)
        print(f"results against those in the repository: {n:,} values in {len(before)} files compared, " + ("all agree" if not wrong else f"{len(wrong)} DIFFER\n  " + "\n  ".join(wrong[:20])), flush=True)
        same = (ROOT / "README.md").read_text() == readme
        print("README.md:", "the same as in the repository" if same else "DIFFERS from the one in the repository", flush=True)
        print("not worked out again, because they need the originals:", ", ".join(KEPT))
        code = 1 if wrong or not same else 0
    print(f"finished in {time.time() - t:.0f} s, exit code {code}")
    return code


if __name__ == "__main__":
    sys.exit(main())
