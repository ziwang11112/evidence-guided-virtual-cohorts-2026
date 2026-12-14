"""Recompute the NHANES editing and selection comparisons from aggregates."""

import csv
from collections import Counter, defaultdict
from itertools import product
from pathlib import Path

import numpy as np


DATA = Path(__file__).resolve().parent / "data"
DRAFTS = range(1, 13)
EDIT = ("PG", "PA", "PB", "FG", "FA", "FB")
SEEDS = {"editing": (141021, 141023, 141027), "selection": (142021, 142023, 142027)}
NAMES = ("clustering (pp)", "regression (standardized)")
GROUPS = [sex + age + "_n3" for sex in "MF" for age in ("20", "40", "60")]
OUTCOMES = ("LBDHDD", "LBXGH", "SBP", "LBXSUA", "LBXSCR", "LBXHGB", "LBXWBCSI", "LBXSGTSI")
SLOPES = [f"b_{y}_{x}" for y in OUTCOMES for x in ("BMXBMI", "SMQ020", "PAQ650")]
COLUMNS = GROUPS + SLOPES


def require(ok, message):
    if not ok:
        raise ValueError(message)


def read(name):
    with (DATA / (name + ".csv")).open(encoding="utf-8", newline="") as fp:
        return list(csv.DictReader(fp))


def index(rows, key):
    mapping = {key(row): row for row in rows}
    require(len(mapping) == len(rows), "Duplicate key in the aggregate release")
    return mapping


def program(row):
    return int(row["draft"]), row["program"]


def estimate(rows, study, expected):
    """Keep an ordered vector for every seed. A seed is never a draft."""
    grouped = defaultdict(dict)
    for row in rows:
        block = grouped[program(row)]
        seed = int(row["seed"])
        require(seed not in block, "Repeated draw")
        values = np.asarray([float(row[c]) for c in COLUMNS])
        require(np.isfinite(values).all(), "Missing or nonfinite estimate")
        block[seed] = values
    require(grouped.keys() == expected, f"{study} program coverage")
    seeds = SEEDS[study]
    require(all(set(g) == set(seeds) for g in grouped.values()), f"{study} seed coverage")
    return {k: np.stack([v[s] for s in seeds]) for k, v in grouped.items()}


def loss(draws, target, omit=None):
    """Average the estimates across seeds before taking absolute differences."""
    result = {}
    for pair, x in draws.items():
        used = x if omit is None else np.delete(x, omit, axis=0)
        delta = np.abs(used.mean(axis=0) - target)
        result[pair] = np.array([delta[:6].mean(), delta[6:].mean()])
    return result


def bootstrap(left, right, seed):
    """Positive means the right-hand strategy had a lower mean absolute error."""
    differences = left - right
    require(differences.shape == (12,), "Contrasts must be paired by draft")
    rng = np.random.default_rng(seed)
    indices = rng.integers(12, size=(20_000, 12))
    lo, hi = np.quantile(differences[indices].mean(axis=1), [0.025, 0.975])
    return np.array([differences.mean(), lo, hi])


def compare(name, left, right, seed):
    gain = bootstrap(left, right, seed)
    wins = int(np.sum(left - right > 1e-10))
    print(f"  {name:<25} {left.mean():.5f} -> {right.mean():.5f}  "
          f"gain {gain[0]:+.5f} [{gain[1]:+.5f}, {gain[2]:+.5f}]  {wins}/12 improved")
    return gain


def edits(target):
    print("Editing the same 12 drafts")
    rows = read("editing")
    draws = estimate(rows, "editing", set(product(DRAFTS, EDIT)))
    errors = loss(draws, target)
    audit = index(read("edit_audit"), program)
    require(errors.keys() == audit.keys(), "Incomplete edit audit")
    require(all(v["scores_changed"] == "False" and int(v["n_changed"]) > 0
                for v in audit.values()), "Unexpected rewrite or unchanged parameters")
    matrix = {a: np.stack([errors[d, a] for d in DRAFTS]) for a in EDIT}
    for j, p in enumerate("AB"):
        print(" ", NAMES[j])
        free = matrix["F" + p][:, j]
        fixed = matrix["P" + p][:, j]
        equal = matrix["FG"][:, j]
        permit = compare("Fixed -> rewrite allowed", fixed, free, 141031)
        change = compare("Equal -> focused (free)", equal, free, 141031)
        compare("Equal -> focused (fixed)", matrix["PG"][:, j], fixed, 141031)
        require(permit[1] < 0 < permit[2], "Unexpected permission interval")
        if j == 0:
            np.testing.assert_allclose([equal.mean(), free.mean()], [2.092041, 2.072150], atol=1e-6)
        else:
            np.testing.assert_allclose([equal.mean(), free.mean()], [0.049714, 0.041721], atol=1e-6)
            np.testing.assert_allclose(change, [0.007993, 0.003856, 0.012295], atol=1e-6)
            require((equal > free).sum() == 10, "Regression wins")

    mismatches = sum(int(float(r["warn_bmi"])) for r in rows)
    corrected = [np.mean([float(audit[d, arm]["mae_bmi_recalculated"]) for d in DRAFTS])
                 for arm in ("FG", "FB")]
    require(mismatches == 362714, "BMI discrepancy count")
    np.testing.assert_allclose(corrected, [0.049223, 0.041446], atol=1e-6)
    print(f"  BMI discrepancy > 0.5 kg/m^2 in {100*mismatches/(4172*len(rows)):.2f}% of rows")
    print(f"  Recalculated BMI, regression MAE (free)  {corrected[0]:.5f} -> {corrected[1]:.5f}")


def decisions(menus):
    """Decode anonymous labels and check matching orders across priorities."""
    rows = read("choices")
    picked = index(rows, lambda r: (int(r["draft"]), r["priority"], int(r["order"])))
    require(picked.keys() == set(product(DRAFTS, "GAB", (1, 2))), "Expected six choices per draft")
    choices = {}
    for d in DRAFTS:
        first = picked[d, "G", 1]["display_order"]
        require(sorted(first) == menus[d], "Unrecognized displayed candidate")
        for p, order in product("GAB", (1, 2)):
            row = picked[d, p, order]
            names = row["display_order"]
            require(names == (first if order == 1 else first[1:] + first[0]), "Order mismatch")
            choice = names["KLM".index(row["selected_label"])]
            require(choice == row["selected_program"], "Label mismatch")
            choices[d, p, order] = choice
    return choices


def distinct_winners(errors, menus):
    return {d for d in DRAFTS if len({
        min(menus[d], key=lambda c: errors[d, c][j]) for j in range(2)
    }) == 2}


def selection(target):
    print("\nChoosing among eligible programs")
    candidates = index(read("candidates"), program)
    require(candidates.keys() == set(product(DRAFTS, "RXY")), "Expected three proposals per draft")
    valid = {k for k, row in candidates.items() if int(row["eligible"])}
    require(set(candidates) - valid == {(6, "X")}, "Eligibility mismatch")
    types = Counter(candidates[d, c]["mechanism"] for d, c in valid if c != "R")
    require(types == {"mixture": 11, "permutation sampling": 6, "pair copulas": 3,
                      "conditional ranks": 3}, "Review classifications")
    menus = {d: sorted(c for b, c in valid if b == d) for d in DRAFTS}
    choices = decisions(menus)
    rows = read("selection")
    draws = estimate(rows, "selection", valid)
    errors = loss(draws, target)
    expected = ([2.673229, 2.306675, 2.243039, 2.318901], [0.060132, 0.055881, 0.051646, 0.055302])
    for j, p in enumerate("AB"):
        print(" ", NAMES[j])
        uniform = np.array([np.mean([errors[d, c][j] for c in menus[d]]) for d in DRAFTS])
        retune = np.array([errors[d, "R"][j] for d in DRAFTS])
        scores = {
            q: np.array([np.mean([errors[d, choices[d, q, order]][j] for order in (1, 2)])
                         for d in DRAFTS]) for q in ("G", p)
        }
        chosen = scores[p]
        gain = compare("Uniform -> focused", uniform, chosen, 142031)
        compare("Retune -> focused", retune, chosen, 142031)
        compare("Equal -> focused", scores["G"], chosen, 142031)
        np.testing.assert_allclose([uniform.mean(), chosen.mean(), retune.mean(), scores["G"].mean()],
                                   expected[j], atol=1e-6)
        np.testing.assert_allclose(gain[1:], ([0.07228, 0.71064], [-0.00231, 0.01151])[j], atol=5e-6)

    same = sum(choices[d, "A", order] == choices[d, "B", order]
               for d, order in product(DRAFTS, (1, 2)))
    agreement = [sum(choices[d, p, 1] == choices[d, p, 2] for d in DRAFTS) for p in "AB"]
    require((same, agreement) == (21, [11, 9]), "Selection agreement")
    different = distinct_winners(errors, menus)
    robust = different.intersection(*(distinct_winners(loss(draws, target, i), menus) for i in range(3)))
    require(len(different) == 7 and robust == {2, 3}, "Leave-one-seed-out check")
    print(f"  Identical choices across A and B in {same}/24 draft-order pairs")
    print(f"  Different hindsight winners in {len(different)}/12 sets, {len(robust)}/12 after every omission")
    print("  Draft 3 (Figure 2)             clustering      regression")
    for c in menus[3]:
        a, b = errors[3, c]
        print(f"    {c}                             {a:.2f}          {b:.4f}")
    warnings = [sum(int(float(r[k])) for r in rows) for k in ("warn_hdl", "warn_bp")]
    require(warnings == [57, 34], "Selection consistency checks")
    weight = np.mean([float(r["weight_mean_mae6"]) for r in rows])
    np.testing.assert_allclose(weight, 0.76, atol=0.005)


def main():
    ref = index(read("reference"), lambda r: r["endpoint"])
    require(ref.keys() == set(COLUMNS), "Expected six groups and 24 slopes")
    target = np.array([float(ref[c]["value"]) for c in COLUMNS])
    edits(target)
    selection(target)
    print("\nAll adaptation checks passed.")


if __name__ == "__main__":
    main()
