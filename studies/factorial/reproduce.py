"""Recalculate four-arm survey contrasts from aggregate mean absolute errors."""

import csv
import math
from itertools import combinations, product
from pathlib import Path
from statistics import mean


HERE = Path(__file__).resolve().parent
DEVELOPMENT = ("BRFSS", "NSCH", "NHIS")
STUDIES = DEVELOPMENT + ("HINTS",)
BLOCKS = range(1, 7)
ARMS = "ABCD"
OUTCOMES = ("pair", "count", "two", "three", "exact_pair", "exact_count")
MATCHED = "count_matched_pair"


def rows(name):
    with (HERE / name).open(encoding="utf-8", newline="") as source:
        return list(csv.DictReader(source))


def check(condition, message):
    if not condition:
        raise ValueError(message)


def losses(row, columns):
    values = {key: float(row[key]) for key in columns}
    for key, value in values.items():
        check(math.isfinite(value) and 0 <= value <= 100, f"Invalid MAE for {key}")
    if "count" in values:
        midpoint = (values["two"] + values["three"]) / 2
        check(abs(values["count"] - midpoint) < 1e-10, "Inconsistent cutoff average")
    return values


def load():
    scores = {}
    for row in rows("scores.csv"):
        key = row["study"], int(row["block"]), row["arm"]
        check(key not in scores, f"Repeated program {key}")
        scores[key] = losses(row, OUTCOMES + (MATCHED,))
    check(set(scores) == set(product(STUDIES, BLOCKS, ARMS)), "Incomplete or unexpected blocks")
    reference = rows("hints_gaussian.csv")
    check(len(reference) == 1, "Expected a single HINTS comparator")
    gaussian = losses(reference[0], OUTCOMES)

    pairs = {study: {} for study in STUDIES}
    for row in rows("pair_errors.csv"):
        study = row["study"]
        pair = row["pair"]
        check(pair not in pairs[study], f"Repeated pair {study} {pair}")
        columns = list(ARMS) + (["Gaussian"] if study == "HINTS" else [])
        pairs[study][pair] = losses(row, columns)
    for study, data in pairs.items():
        names = [pair.split("+") for pair in data]
        items = set().union(*names)
        expected = {frozenset(link) for link in combinations(items, 2)}
        check(len(items) == 6 and len(data) == 15 and set(map(frozenset, names)) == expected,
              f"Expected 15 distinct pairs of six items in {study}")
        targets = arm_means(scores, [study], "pair")
        if study == "HINTS":
            targets["Gaussian"] = gaussian["pair"]
        for arm, target in targets.items():
            observed = mean(pair[arm] for pair in data.values())
            check(abs(observed - target) < 1e-10, f"Pair MAE mismatch for {study} {arm}")
    return scores, pairs, gaussian


def arm_means(scores, studies, outcome):
    return {arm: mean(mean(scores[s, b, arm][outcome] for b in BLOCKS) for s in studies)
            for arm in ARMS}


def contrasts(errors):
    a, b, c, d = (errors[arm] for arm in ARMS)
    result = {"labels": ((b - a) + (d - c)) / 2,
              "choice": ((c - a) + (d - b)) / 2,
              "interaction": (b - a) - (d - c)}
    if "Gaussian" in errors:
        result["Gaussian-A"] = errors["Gaussian"] - a
    return result


def block_effects(scores, studies, outcome):
    return [contrasts({arm: scores[s, b, arm][outcome] for arm in ARMS})
            for s, b in product(studies, BLOCKS)]


def hints_decisions(scores, pairs, gaussian):
    """Omit one entire item pair across all ages. Each remaining pair weighs 1/14."""
    estimates = {}
    for outcome in ("pair", "exact_pair"):
        errors = arm_means(scores, ["HINTS"], outcome)
        estimates[outcome] = contrasts(dict(errors, Gaussian=gaussian[outcome]))
    per_pair = [contrasts(row) for row in pairs["HINTS"].values()]
    for term in ("labels", "choice", "Gaussian-A"):
        sampled = estimates["pair"][term]
        exact = estimates["exact_pair"][term]
        gains = [row[term] for row in per_pair]
        omitted = [mean(gains[:i] + gains[i + 1:]) for i in range(len(gains))]
        passes = len(BLOCKS) >= 5 and sampled >= 0.05 and exact > 0 and min(omitted) > 0
        yield term, sampled, exact, min(omitted), max(omitted), sum(g > 0 for g in gains), passes


def main():
    scores, pairs, gaussian = load()
    groups = [(s, [s]) for s in DEVELOPMENT] + [("Development", DEVELOPMENT), ("HINTS", ["HINTS"])]
    print(f"Verified {len(scores)} programs in {len(scores) // 4} complete blocks.")
    print("Errors and contrasts in percentage points. Positive main effects favor labels or choice.")
    print("\nSampled MAE, matched effects and number of blocks with positive effects")
    print("Group        Outcome         A         B         C         D    Labels    Choice     Inter   L+   C+")
    for name, studies in groups:
        for outcome in ("pair", "count", "two", "three"):
            errors = arm_means(scores, studies, outcome)
            blocks = block_effects(scores, studies, outcome)
            means = [mean(row[key] for row in blocks) for key in ("labels", "choice", "interaction")]
            positives = [sum(row[key] > 0 for row in blocks) for key in ("labels", "choice")]
            print(f"{name:12} {outcome:5}" + "".join(f"{v:10.6f}" for v in errors.values())
                  + "".join(f"{v:+10.6f}" for v in means) + "".join(f"{n:5}" for n in positives))

    print("\nExact pair label effect before and after count matching")
    print("The final two columns give matched minus original pair MAE within each glossary.")
    print("Group           Original      Matched        Named          IDs")
    for name, studies in groups:
        original = arm_means(scores, studies, "exact_pair")
        matched = arm_means(scores, studies, MATCHED)
        values = [contrasts(row)["labels"] for row in (original, matched)]
        values.extend(mean(matched[a] - original[a] for a in arms) for arms in ("AC", "BD"))
        print(f"{name:12}" + "".join(f"{v:+13.6f}" for v in values))

    errors = arm_means(scores, ["HINTS"], "pair")
    masked = (errors["B"] + errors["D"]) / 2
    named = (errors["A"] + errors["C"]) / 2
    print(f"\nHINTS sampled pair MAE with IDs {masked:.6f}, with labels {named:.6f},"
          f" relative reduction {(masked - named) / masked:.2%}")
    print("HINTS sampled Gaussian MAE and gain over Gaussian for arm A")
    for outcome in ("pair", "count", "two", "three"):
        a = arm_means(scores, ["HINTS"], outcome)["A"]
        print(f"{outcome:10} {gaussian[outcome]:.6f} {gaussian[outcome] - a:+.6f}")
    print("\nHINTS pair robustness, sampled leave-one-pair-out range and positive pairs")
    print("Contrast       Sampled       Exact         Min         Max    Pairs   Pass")
    for key, sampled, exact, low, high, positive, passes in hints_decisions(scores, pairs, gaussian):
        print(f"{key:10} {sampled:+11.6f} {exact:+11.6f} {low:+11.6f} {high:+11.6f}"
              f"    {positive:2}/15   {'yes' if passes else 'no'}")


if __name__ == "__main__":
    main()
