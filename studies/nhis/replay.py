"""Local aggregate-only reproduction. Python 3.10+, numpy. No participant records or APIs."""

import json, math
from pathlib import Path
from score import encode, analyze, read_rows

R = Path(__file__).resolve().parent / "data"


def read(fn):
    return json.loads((R / fn).read_text(encoding="utf-8-sig"))


def check(v, w):
    if not math.isclose(float(v), float(w), abs_tol=1e-9, rel_tol=1e-12):
        raise ValueError((v, w))


ys = read_rows("draws.csv")
zs = read_rows("choices.csv")
assert len(ys) == 108 and len(zs) == 72
programs, cells, contrasts, coverage = analyze(*encode(ys, zs), read("measured.json"))
for file, result in [("programs.csv", programs), ("cells.csv", cells), ("contrasts.csv", contrasts)]:
    truth = read_rows(file)
    for actual, recorded in zip(result, truth, strict=True):
        assert actual.keys() == recorded.keys()
        for k, v in actual.items():
            if isinstance(v, str):
                assert v == recorded[k]
            else:
                check(v, recorded[k])
    print("Matched", file, len(truth))
for row in contrasts:
    if row["primary"] or row["intervention"] == "G" and row["comparator"] == "iG":
        print(
            "{endpoint} {comparator} -> {intervention}   MAE {comparator_mae:.4f} -> {intervention_mae:.4f}   wins {wins}/{n}".format(
                **row
            )
        )
d = read_rows("access_decomposition.csv")
for r in d:
    for prefix in ("y22", "y23", "virtual"):
        f = lambda key: float(r[prefix + "_" + key])
        check(f("sum") - f("both"), f("union"))
        check(f("union") + f("lift"), f("conditional"))
    check(sum(float(r["gap_" + term]) for term in ("earlier", "rounding", "overlap", "burden")), r["gap_total"])
    check(float(r["virtual_conditional"]) - float(r["y23_conditional"]), r["gap_total"])
    check(
        next(v["estimate"] for v in cells if v["feature"] == "B" and v["arm"] == "G" and v["cell"] == r["cell"]),
        r["virtual_conditional"],
    )
    check(
        next(v["estimate"] for v in cells if v["feature"] == "iB" and v["arm"] == "G" and v["cell"] == r["cell"]),
        r["virtual_union"],
    )
agg = read("diagnostic.json")["means"]
for k in agg:
    check(sum(float(r[k]) for r in d) / len(d), agg[k])
print("Signed gap, pp", round(agg["gap_total"], 4))


def verify_figure():
    chart = read("nhis_summary.json")
    for k in "ABCD":
        t = next(r for r in contrasts if r["intervention"] == "G" and r["comparator"] == "iG" and r["endpoint"] == k)
        for x, y in [("agent", "intervention_mae"), ("control", "comparator_mae"), ("wins", "wins")]:
            check(t[y], chart["loss"][k][x])
    for x, y in [("measured", "y23"), ("agent", "virtual")]:
        for k, v in chart[x].items():
            check(agg[y + "_" + k], v)
    print("Verified both panels of the NHIS 2023 figure.")


verify_figure()
