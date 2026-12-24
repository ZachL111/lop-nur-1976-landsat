"""The verdict of PREDICTIONS.md, section 4, from the results files.   Writes results/verdict.json and results/scorecard.csv"""
import csv
import datetime as dt
import json
import math

import mss

R = mss.ROOT / "results"
NUMBERS = {
    "test1": {"PASS": 1.0},
    "test2": {"PASS": 1.5, "UNCLEAR": 0.6, "FAIL": 0.2},
    "test3": {"PASS": 2.0, "UNCLEAR": 0.7, "NO DATA": 0.8, "FAIL": 0.02},
    "test4": {"PASS": 2.0, "UNCLEAR": 0.7, "FAIL": 0.1},
    "test6": {"PASS": 1.5, "UNCLEAR": 0.7, "FAIL": 0.3},
    "test7": {"PASS": 10.0, "UNCLEAR": 1.0, "NO DATA": 1.0, "FAIL": 0.1},
    "test8": {"PASS": 1.5, "UNCLEAR": 1.0, "NO DATA": 1.0, "FAIL": 0.05},          # Addendum 2
}
M, P = (0.25, 0.1), (3.0, 0.5)              # central, least favourable


def load(name):
    return json.loads((R / name).read_text())


def results():
    place, look = load("place.json"), load("lookalikes.json")
    return dict(test1=load("test1_files.json")["result"], test2=place["test2"]["result"], test3=place["test3_result"], test4=load("test4_snow.json")["result"], test5=look["result"],
                test6=load("test6_blind.json")["result"], test7=load("test7_records.json")["result"], test8=load("test8_kh9.json")["result_for_verdict"])


def rates():
    g = load("lookalikes.json")["groups"]
    worst = max(g.values(), key=lambda x: x["rate"])        # the group with the higher rate of hits, as in Test 5
    return worst["window_lasting_rate"], worst["window_rate_upper95"], (worst["windows_with_hit"] + 0.5) / (worst["windows"] + 1)       # the third is the stricter one of Addendum 1


def odds(res, m, p, w, least=False):
    out = m * p / w
    for t, table in NUMBERS.items():
        x = table[res[t]]
        if t == "test7":                        # Addendum 4: 5 or 0.2 if Landsat cannot tell from which test the new mark comes
            x = load("test7_records.json").get("number", x)
            assert x in {"PASS": (10.0, 5.0), "FAIL": (0.1, 0.2)}.get(res[t], (1.0,)), "this number is not in the rules"
        out *= math.sqrt(x) if least and x > 1 else x
    return out


def share(o):
    return o / (1 + o)


def scale(res, central, least, strict):
    if res["test1"] != "PASS":
        return "NO VERDICT"
    if min(central, strict) >= 0.99 and least >= 0.90 and all(res[t] == "PASS" for t in ("test1", "test2", "test3", "test4", "test5")):
        return "CONFIRMED"
    if min(central, strict) >= 0.90 and "FAIL" not in res.values():
        return "SUPPORTED"
    return "REFUTED" if central <= 0.10 else "UNDETERMINED"


def main():
    res = results()
    w, w_least, w_strict = rates()
    c, l, strict = share(odds(res, M[0], P[0], w)), share(odds(res, M[1], P[1], w_least, True)), share(odds(res, M[0], P[0], w_strict))
    # each number alone at its other end, the rest central
    moves = dict(m=share(odds(res, M[1], P[0], w)), P=share(odds(res, M[0], P[1], w)), w=share(odds(res, M[0], P[0], w_least)), tests=share(odds(res, M[0], P[0], w, True)))
    most = min(moves, key=moves.get)
    out = dict(results=res, m=M, P=P, w=[w, w_least, w_strict], odds=[odds(res, M[0], P[0], w), odds(res, M[1], P[1], w_least, True)], central=c, central_strict=strict, least_favourable=l, one_number_changed=moves, moves_most=most, verdict=scale(res, c, l, strict))
    # the same factor by factor, for the table in the paper: by the rule, stricter, least favourable
    names = {"test2": "Test 2", "test3": "Test 3", "test4": "Test 4", "test6": "Test 6", "test7": "Test 7", "test8": "Test 8"}
    show = lambda x: f"{x:.3g}"
    number = lambda t: load("test7_records.json")["number"] if t == "test7" else NUMBERS[t][res[t]]
    out["factors"] = [["m, chance that such a test leaves a mark that is seen", show(M[0]), show(M[0]), show(M[1])], ["P, how much the place spoke for the test before the book was opened", show(P[0]), show(P[0]), show(P[1])],
                      ["w, chance that nature puts such a patch into the window", show(w), show(w_strict), show(w_least)]]
    out["factors"] += [[f"{n}, {res[t]}", show(number(t)), show(number(t)), show(math.sqrt(number(t)) if number(t) > 1 else number(t))] for t, n in names.items()]
    for i, total in enumerate((odds(res, M[0], P[0], w), odds(res, M[0], P[0], w_strict), odds(res, M[1], P[1], w_least, True)), 1):       # the table must give the odds
        parts = [float(r[i]) for r in out["factors"]]
        assert abs(math.prod([parts[0], parts[1], 1 / parts[2], *parts[3:]]) / total - 1) < 0.02
    (R / "verdict.json").write_text(json.dumps(out, indent=1))
    t1, pl, t4, t5, t6, t7 = load("test1_files.json"), load("place.json"), load("test4_snow.json"), load("lookalikes.json"), load("test6_blind.json"), load("test7_records.json")
    t8 = load("test8_kh9.json")
    day = lambda d: f"{int(d[8:])} {dt.date.fromisoformat(d):%B %Y}"
    worst = max(t5["groups"].values(), key=lambda x: x["rate"])
    rows = [("1", "The change is in the original files", res["test1"], "; ".join(f"{n}: {t1[k]['as_they_are']['B5']['contrast_pct']:+.2f} %" for k, n in (("collection2", "present processing"), ("collection1", "older processing"))), "results/test1_files.json"),
            ("2", "The same place on all other dates", res["test2"], f"{pl['test2']['n']} control dates, {pl['test2']['lowest']:+.1f} to {pl['test2']['highest']:+.1f} %; by the strength, at the limit: {', '.join(map(day, pl['test2']['hits'])) or 'none'}", "results/place.json"),
            ("3", "When the ground changed", res["test3"], f"three days before: {pl['test3a_result']}; equal sun: s = {pl['test3b']['strength']:+.2f}, error {pl['test3b']['error']:.2f}", "results/place.json"),
            ("4", "Snow or frost", res["test4"], "; ".join(f"{day(d)}: snow worse than silt by {x['as_it_is']['snow_minus_silt']:.1f} in chi-square" for d, x in t4["dates"].items()), "results/test4_snow.json"),
            ("5", "How often nature does it", res["test5"], f"{worst['hits']} hits in {worst['trials']:,} places ({100 * worst['rate']:.1f} %, upper limit {100 * worst['rate_upper95']:.1f} %)", "results/lookalikes.json"),
            ("6", "A look by someone who does not know", res["test6"], "its first three areas lie " + ", ".join(f"{a['km_from_C']:.1f}" for a in t6["areas"][:2]) + f" and {t6['areas'][2]['km_from_C']:.1f} km from C", "results/test6_blind.json"),
            ("7", "Records of the burst point", res["test7"], t7["key_number"], "results/test7_records.json"),
            ("8", "Three days after the test (KH-9)", res["test8"], t8["key_number"], "results/test8_kh9.json")]
    with open(R / "scorecard.csv", "w", newline="") as f:
        csv.writer(f).writerows([("test", "question", "result", "key number", "file"), *rows])
    for r in rows:
        print(" | ".join(r))
    print({k: (v if not isinstance(v, float) else round(v, 4)) for k, v in out.items()})


if __name__ == "__main__":
    main()
