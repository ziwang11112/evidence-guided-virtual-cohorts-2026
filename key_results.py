"""Recalculate the main results from released aggregate CSVs with standard Python."""

import csv
from itertools import product
from math import isclose, isfinite
from pathlib import Path
from statistics import mean


STUDIES = Path(__file__).resolve().parent / "studies"
SURVEYS = ("BRFSS", "NSCH", "NHIS", "HINTS")
GROUPS = ("M20", "M40", "M60", "F20", "F40", "F60")


def read(path, *keys):
    """Index a CSV by its unique row identifiers."""
    rows = {}
    with (STUDIES / path).open(encoding="utf-8-sig", newline="") as stream:
        for row in csv.DictReader(stream):
            key = row[keys[0]] if len(keys) == 1 else tuple(row[k] for k in keys)
            if key in rows:
                raise ValueError(f"Duplicate {key} in {path}")
            rows[key] = row
    return rows


def number(row, field):
    value = float(row[field])
    if not isfinite(value):
        raise ValueError(f"Nonfinite value in {field}")
    return value


def four_surveys():
    scores = read("factorial/scores.csv", "study", "block", "arm")
    pairs = read("factorial/pair_errors.csv", "study", "pair")
    if set(scores) != set(product(SURVEYS, "123456", "ABCD")) or len(pairs) != 60:
        raise ValueError("Expected six complete four-arm blocks and 15 pairs per survey")

    print("Pair prevalence | mean absolute error in percentage points (pp)")
    print("Survey      IDs   Descriptions   Reduction   Pairs improved")
    for study in SURVEYS:
        # A/B allow family choice, C/D prescribe a pairwise family.
        def average(arms, field):
            return mean(number(scores[study, b, a], field) for b, a in product("123456", arms))

        rows = [r for (s, _), r in pairs.items() if s == study]
        if len(rows) != 15:
            raise ValueError(f"Expected 15 pairs in {study}")
        for arm in "ABCD":
            if not isclose(mean(number(r, arm) for r in rows), average(arm, "pair"), abs_tol=1e-10):
                raise ValueError(f"Inconsistent pair errors for {study} arm {arm}")
        ids, named = average("BD", "pair"), average("AC", "pair")
        improved = sum(number(r, "A") + number(r, "C") < number(r, "B") + number(r, "D")
                       for r in rows)
        print(f"{study:<8} {ids:6.3f} {named:14.3f} {1 - named / ids:11.1%} {improved:13d}/15")
        if study == "HINTS":
            before, after = (average("BD", f) - average("AC", f)
                             for f in ("exact_pair", "count_matched_pair"))
            print(f"HINTS gain from descriptions (exact probabilities): {before:.3f} pp")
            print(f"After reallocating overlap at fixed rates and counts: {after:.3f} pp")

    example = read("factorial/hints_figure1_counts.csv", "program")
    if set(example) != {"HINTS_01_A", "HINTS_01_B"}:
        raise ValueError("Missing or unexpected Figure 1 programs")
    print("\nFigure 1 | reporting both conditions, ages 45-64")
    for arm, label in (("B", "IDs"), ("A", "Descriptions")):
        row = example[f"HINTS_01_{arm}"]
        n, both = int(row["synthetic_n"]), int(row["both"])
        total = both + int(row["one_only"]) + int(row["neither"])
        if row["age"] != "45-64" or total != n or n != 90000:
            raise ValueError(f"Invalid Figure 1 counts for {label}")
        print(f"{label:<12} {both:,} / {n:,} = {both / n:.2%}")


def nhanes():
    data = read("nhanes/data/draw_estimates.csv", "key", "seed")
    reference = read("nhanes/data/measured.csv", "feature")
    programs = [f"V{arm}{i}2" for arm in "RST" for i in range(6)]
    seeds = ("133021", "133023", "133027")
    final = {k: r for k, r in data.items() if r["stage"] == "2"}
    if set(final) != set(product(programs, seeds)):
        raise ValueError("Expected 18 final NHANES programs with three draws each")
    if any(sum(number(r, f"{g}_size") for g in GROUPS) != 4172 for r in final.values()):
        raise ValueError("Expected 4,172 records per draw")

    def errors(columns):
        # Average the three draws first, then weight endpoints equally within a program.
        def loss(program, predicted, measured):
            estimate = mean(number(final[program, seed], predicted) for seed in seeds)
            return abs(estimate - number(reference[measured], "measured"))

        return [mean(loss(p, pred, ref) for pred, ref in columns) for p in programs]

    def report(label, columns, digits):
        control = errors(columns)
        model = errors([(joint, joint) for _, joint in columns])
        wins = sum(m < c for m, c in zip(model, control))
        print(f"{label:<27} {mean(control):12.{digits}f} {mean(model):9.{digits}f} {wins:12d}/18")

    print("\nNHANES | mean absolute error across final programs")
    print("Analysis                    Independence     Joint   Joint closer")
    for k in (3, 2):
        report(f"At least {k} findings (pp)", [(f"{g}_p{k}", f"{g}_n{k}") for g in GROUPS], 2)
    coefficients = [field for field in reference if field.startswith("b_")]
    if len(coefficients) != 24:
        raise ValueError("Expected 24 standardized coefficients")
    report("Standardized coefficients", [("c_" + b[2:], b) for b in coefficients], 3)


if __name__ == "__main__":
    four_surveys()
    nhanes()
