"""Does the number checker notice errors? Plant them one at a time in a copy of the text and look.

    python tools/test_checker.py        exit code 0 only if every error of the first list is noticed and the unchanged copy is clean

The second list holds errors that the checker cannot see. They are planted too, and shown to pass, so that nobody takes the checker for more
than it is. People have to read for errors like these.

The copy is made in a temporary folder, so nothing in the repository changes. The PDF in the copy is not built again. That the PDF does not
show a changed number would give every error away, so these messages do not count here.
"""
import concurrent.futures as cf
import pathlib
import queue
import shutil
import subprocess
import sys
import tempfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
WORKERS = 6
P, M, N, W, L = "paper/paper.typ", "README.md", "paper/stated_numbers.csv", "paper/stated_words.csv", "paper/refs.typ"
CASES = [
    # name of the error, then file, what stands there, what is planted
    ("computed number wrong", (P, '#v("3.3", "summary/km_from_centre/G0")', '#v("2.3", "summary/km_from_centre/G0")')),
    ("computed number rounded too roughly", (P, '#v("376", "summary/lookalikes/darker_hits")', '#v("400", "summary/lookalikes/darker_hits", digits: -2)')),
    ("right number in the place of another", (P, '#v("25", "summary/lookalikes/window_rate", scale: 100) % hold a place', '#v("3", "summary/lookalikes/rate", scale: 100) % hold a place')),
    ("wrong unit of a computed number", (P, '#v("36", "summary/days/between") days before', '#v("36", "summary/days/between") hours before')),
    ("contrast in place of the strength", (P, '#v("98", "verdict/central", scale: 100) %. Counted', '#v("95", "verdict/central_strict", scale: 100) %. Counted')),
    ("wrong latitude of the patch", (P, '#f("40.8070", "rules")', '#f("40.8170", "rules")')),
    ("wrong yield from a source", (P, '#f("4", "telegadas") megatons, in the air', '#f("6", "telegadas") megatons, in the air')),
    ("wrong height of the burst", (P, '#f("3,500", "zhang") m', '#f("2,500", "zhang") m')),
    ("wrong unit of a stated number", (P, '#f("7,000", "inr") feet', '#f("7,000", "inr") metres')),
    ("rule changed in the text", (P, 'Our rule asked for #f("8", "rules") km', 'Our rule asked for #f("12", "rules") km')),
    ("rule changed in the text and in the table", (P, 'the rule allowed #f("2.5", "rules")', 'the rule allowed #f("3.5", "rules")'), (N, "rules,2.5,", "rules,3.5,")),
    ("number of tests", (P, "We checked that claim with eight tests", "We checked that claim with nine tests")),
    ("number of tests in the text and in the table", (P, "We checked that claim with eight tests", "We checked that claim with nine tests"), (W, "We checked that claim with eight tests", "We checked that claim with nine tests")),
    ("number of passed tests", (P, "Three tests passed", "Four tests passed")),
    ("number of tests without a clear answer", (P, "none failed, and five gave no clear answer", "none failed, and four gave no clear answer")),
    ("tests needed for the best verdict", (P, "a pass in Tests 1 to 5", "a pass in Tests 1 to 3")),
    ("chance in words", (P, "in only one case of ten", "in only one case of two")),
    ("day of the first picture", (P, 'onto that of #f("27", "rules") October 1976', 'onto that of #f("27", "rules") October 1975')),
    ("years in the table of data", (P, "October 1972 to December 1978", "October 1976 to December 1978")),
    ("years of the film", (P, "frames of July 1976 to June 1979", "frames of July 1975 to June 1979")),
    ("month of the target picture", (P, 'picture of #f("11", "rules") September 1976', 'picture of #f("11", "rules") October 1976')),
    ("months in words", (P, "freshly marked two months before the test", "freshly marked six months before the test")),
    ("weeks in words", (P, "Landsat sees two weeks later", "Landsat sees four weeks later")),
    ("result of a test in the text", (P, "Test 5 is UNCLEAR", "Test 5 is PASS")),
    ("verdict in the abstract", (P, "The verdict is “supported”, not confirmed", "The verdict is “confirmed”")),
    ("verdict in the results", (P, "The verdict is SUPPORTED", "The verdict is CONFIRMED")),
    ("first verdict", (P, "after a first verdict of “undetermined”", "after a first verdict of “supported”")),
    ("limit of the verdict", (P, "SUPPORTED needs at least #f(\"90\", \"rules\")", "SUPPORTED needs at least #f(\"80\", \"rules\")")),
    ("number without a mark", (P, "We checked that claim with eight tests", "We checked that claim with eight tests in 90 minutes")),
    ("odds in Table 4", (P, '#v("53", "summary/odds/central")', '#v("63", "summary/odds/central")')),
    ("columns of Table 4 exchanged", (P, '*#v("94.6", "verdict/central_strict", scale: 100) %*], [*#v("17.7", "verdict/least_favourable", scale: 100) %*', '*#v("17.7", "verdict/least_favourable", scale: 100) %*], [*#v("94.6", "verdict/central_strict", scale: 100) %*')),
    ("source that is not in the list", (P, '#f("50", "zimmerman")', '#f("50", "nobody")')),
    ("result that does not exist", (P, '"summary/km_from_centre/G0")', '"summary/km_from_center/G0")')),
    ("sentence deleted, row left behind", (P, "We checked that claim with eight tests. ", "")),
    ("year in the title", ("paper/meta.json", "17 November 1976", "17 November 1977")),
    ("author in the citation file", ("CITATION.cff", "given-names: Zachary J.", "given-names: Zachary")),
    ("year of a reference", (L, "Science and Global Security 5, 205 to 244, 1995", "Science and Global Security 5, 205 to 244, 1996")),
    ("link of a reference", (L, "10.1080/08929889508426423", "10.1080/08929889508426422")),
    ("name of another satellite", (P, "In a Landsat 2 picture taken", "In a Landsat 1 picture taken")),
    ("name of another film satellite", (P, "The film pictures of the spy satellite KH-9", "The film pictures of the spy satellite KH-4")),
    ("frame of the film", (P, "D3C1212-400951F009", "D3C1212-400951F010")),
    ("version of the AI", (P, "Claude Opus 5.6, so", "Claude Opus 4.6, so")),
    ("licence", (P, "the text under CC BY 4.0", "the text under CC BY 3.0")),
    ("a computed number in the README", (M, "3.3 km from the centre of the patch", "2.3 km from the centre of the patch")),
    ("a year in the README", (M, "On 17 November 1976 China", "On 17 November 1977 China")),
    ("version of Python in the README", (M, "Python 3.12 or newer", "Python 3.8 or newer")),
    ("verdict in the README", (M, "Verdict: SUPPORTED", "Verdict: CONFIRMED")),
    ("result of a test in the README", (M, "| 4 | Snow or frost | PASS", "| 4 | Snow or frost | FAIL")),
    ("name of a program in the README", (M, "`code/lookalikes.py`", "`code/look_alikes.py`")),
    ("the odds of the time before the book", (P, '"verdict/central", scale: 100) %. Counted', '"summary/without_the_book/central", scale: 100) %. Counted')),
    ("cannot in place of can", (P, "Air explosions can leave marks", "Air explosions cannot leave marks")),
    ("worse in place of better", (P, "December snow fits worse, by", "December snow fits better, by")),
    ("east in place of west", (P, "km south-west of C, with a small", "km south-east of C, with a small")),
]
UNSEEN = [
    # errors that pass: none of them touches a number, a name or a phrase of the tables
    ("do in place of do not", (P, "Earthquake stations do not settle the place", "Earthquake stations do settle the place")),
    ("the wrong picture", (P, "fig4_time.png", "fig3_dates.png")),
    ("after in place of before", (P, "each before the data that it deals with", "each after the data that it deals with")),
    ("a sentence left out", (P, " No measured burst point is known to us.", "")),
    ("the wrong table named", (P, "inside the patch (@fig-places)", "inside the patch (@fig-time)")),
    ("heads of a table exchanged", (P, "[*By the rule*], [*Stricter*]", "[*Stricter*], [*By the rule*]")),
    ("a number of a source changed in the text and in the table", (P, '#f("30", "kh9") dollars', '#f("40", "kh9") dollars'), (N, "kh9,30,", "kh9,40,")),
]


def run(folder):
    r = subprocess.run([sys.executable, str(folder / "tools" / "check_numbers.py")], capture_output=True, text=True, cwd=folder)
    lines = r.stdout.splitlines()
    if not lines or r.returncode not in (0, 1):
        raise SystemExit("the checker itself broke:\n" + r.stdout[-500:] + r.stderr[-1500:])
    return r.returncode, [x for x in lines[:-1] if not x.startswith("PDF: ") and "the PDF does not show" not in x]


def make_copy(copy):
    copy.mkdir()
    for name in ("paper", "results", "code", "tools"):
        shutil.copytree(ROOT / name, copy / name, ignore=shutil.ignore_patterns("__pycache__"))
    for f in ROOT.rglob("*"):                               # large files only by their name, because the checker asks whether they are there
        name = f.relative_to(ROOT)
        if f.is_file() and name.parts[0][0] != "." and name.parts[:2] != ("data", "external") and not (copy / name).exists():
            (copy / name).parent.mkdir(parents=True, exist_ok=True)
            shutil.copy(f, copy / name) if f.stat().st_size < 200000 else (copy / name).touch()


def plant(copy, edits):
    """Put one error into the copy, let the checker look, and take the error out again."""
    before = {f: (copy / f).read_text() for f, _, _ in edits}
    for f, old, new in edits:
        (copy / f).write_text((copy / f).read_text().replace(old, new, 1))
    result = run(copy)
    for f, text in before.items():
        (copy / f).write_text(text)
    return result


def main():
    gone = [f"{name}: no longer in {f}: {old}" for name, *edits in CASES + UNSEEN for f, old, _ in edits if old not in (ROOT / f).read_text()]
    if gone:
        raise SystemExit("The text has changed. Bring these planted errors up to date:\n" + "\n".join(gone))
    missed = seen = 0
    with tempfile.TemporaryDirectory() as t, cf.ThreadPoolExecutor(WORKERS) as ex:
        copies = [pathlib.Path(t) / str(k) for k in range(WORKERS)]         # each worker has its own copy, with one error in it at a time
        list(ex.map(make_copy, copies))
        for code, found in ex.map(run, copies):
            missed += code != 0 or bool(found)
        print(f"unchanged copies: {'clean' if not missed else 'NOT clean'}")
        free = queue.Queue()
        for copy in copies:
            free.put(copy)

        def one(case):
            copy = free.get()
            try:
                return plant(copy, case[1:])
            finally:
                free.put(copy)

        for (name, *edits), (code, found) in zip(CASES + UNSEEN, ex.map(one, CASES + UNSEEN)):
            expected = (name, *edits) in CASES
            ok = code == 1 and bool(found)
            missed += expected and not ok
            seen += ok and not expected
            print(f"{'noticed' if ok else 'MISSED ' if expected else 'passes '}  {name}" + (f": {found[0][:150]}" if found else ""))
        dirty = sum(code != 0 or bool(found) for code, found in ex.map(run, copies))
        print(f"copies put back: {'clean' if not dirty else 'NOT clean'}")
        missed += dirty
    print(f"{len(CASES)} errors planted, {len(CASES) - missed} noticed; {len(UNSEEN)} errors that it cannot see planted, {len(UNSEEN) - seen} passed" if missed <= len(CASES) else "the unchanged copy is not clean")
    return 1 if missed else 0


if __name__ == "__main__":
    sys.exit(main())
