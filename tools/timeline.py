"""Were the rules on GitHub before the data were opened, and were they left as they were? Compares commit times, GitHub's own record of the pushes, and the opening times.
Two of these lists are our own copies: the opening times were written down by the programs and by hand as the work went on, and the record of the pushes was fetched from GitHub.

    python tools/timeline.py            -> results/timeline.json, exit code 1 if any order is wrong
    python tools/timeline.py --github   asks GitHub again for the push times -> data/manifest/github_pushes.csv
"""
import csv
import json
import os
import pathlib
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
MAN = ROOT / "data" / "manifest"
REPO = "ZachL111/lop-nur-1976-landsat"
# key, name in the table, commit with the last rule needed, commit with the result
ROWS = [("1", "1. Original files", "14bbd72", "a8484b2"), ("2", "2, 3. All other dates", "14bbd72", "8137789"), ("4", "4. Snow or frost", "14bbd72", "65c73b0"), ("5", "5. How often nature does it", "e0bb6b9", "642998a"),
        ("6", "6. Blind look", "14bbd72", "ba5d665"), ("7b", "7. Burst mark, film of 20 November", "1248f64", "a68ffdd"), ("7c", "7. Burst mark, 1976 against 1977", "c8bfdb0", "623acaf"),
        ("7a", "7. Written records, the book", "14bbd72", "fb7522c"), ("8", "8. Film of 20 November", "1248f64", "67fcafd"), ("8b", "8. The same, second measure", "25ef280", "67fcafd")]


def git(*a):
    return subprocess.run(["git", *a], cwd=ROOT, capture_output=True, text=True, check=True).stdout.strip()


def commit_time(h):
    return git("log", "-1", "--format=%cd", "--date=format-local:%Y-%m-%dT%H:%M:%S", h)


def only_grown():
    """Every version of PREDICTIONS.md must hold all lines of the one before, and the one on the disk all lines of the last."""
    numbers = [line.split("\t") for line in git("log", "--numstat", "--format=", "--", "PREDICTIONS.md").splitlines() if line.strip()]
    now = [line.split("\t") for line in git("diff", "--numstat", "HEAD", "--", "PREDICTIONS.md").splitlines() if line.strip()]
    return len(numbers), sum(int(q[1]) for q in numbers + now)


def main():
    os.environ["TZ"] = "UTC"
    if "--github" in sys.argv:
        r = subprocess.run(["gh", "api", f"repos/{REPO}/activity?per_page=100", "--jq", '.[] | [.timestamp, .activity_type, .after] | @tsv'], capture_output=True, text=True, check=True).stdout
        with open(MAN / "github_pushes.csv", "w", newline="") as f:
            w = csv.writer(f, lineterminator="\n")
            w.writerow(["time (UTC, GitHub's clock)", "what", "newest commit in the push"])
            w.writerows([a.rstrip("Z"), b, c] for a, b, c in sorted(line.split("\t") for line in r.splitlines()))
    pushes = list(csv.reader(open(MAN / "github_pushes.csv")))[1:]
    order = git("log", "--reverse", "--format=%H").split()
    opened = {r[0]: r[1] for r in list(csv.reader(open(MAN / "opened.csv")))[1:]}

    def pushed(h):
        i = order.index(git("rev-parse", h))
        return min(a for a, _, c in pushes if c in order and order.index(c) >= i)
    short, out, bad = lambda t: t[11:], [], []
    for key, name, rule, result in ROWS:
        a, p, o, z = commit_time(rule), pushed(rule), opened[key], commit_time(result)
        if not (a < o and p < o):
            bad.append(f"{name}: rules {a}, on GitHub {p}, data opened {o}")
        if not o < z:
            bad.append(f"{name}: result {z} before the data were opened {o}")
        out.append(dict(key=key, name=name, rules=short(a), on_github=short(p), opened=short(o), result=short(z), rule_commit=rule, result_commit=result))
    versions, gone = only_grown()
    if gone:
        bad.append(f"PREDICTIONS.md: {gone} line(s) were changed or taken out")
    json.dump(dict(date="24 December 2026", rows=out, versions_of_the_rules=versions, lines_changed_or_taken_out=gone, problems=bad), open(ROOT / "results" / "timeline.json", "w"), indent=1)
    print(f"{'test':38}{'rules':>10}{'on GitHub':>11}{'opened':>10}{'result':>10}")
    for r in out:
        print(f"{r['name']:38}{r['rules']:>10}{r['on_github']:>11}{r['opened']:>10}{r['result']:>10}")
    print("\n".join(bad) if bad else f"every rule was on GitHub before its data were opened; PREDICTIONS.md has {versions} versions, and none took anything out")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
