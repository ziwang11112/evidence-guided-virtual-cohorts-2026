"""Reconstruct 2024 selection, reuse and job accounting from archived aggregates."""

import itertools
import json
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent
OUTPUT = ROOT.parents[1] / "outputs" / "reuse.json"
PANELS = "123456"
ORDERS = "123"
PREFIX = {"BRFSS": "a", "NSCH": "c", "NHIS": ""}
TASKS = ("pairs", "count")
PATTERNS = np.array(list(itertools.product((0, 1), repeat=6)))
ENDPOINTS = np.array([
    [x[i] * x[j] for i, j in itertools.combinations(range(6), 2)]
    + [int(sum(x) >= 2), int(sum(x) >= 3)]
    for x in PATTERNS
])


def read(stem):
    return json.loads((ROOT / f"{stem}.json").read_bytes())


def require(condition, message):
    if not condition:
        raise ValueError(message)


def rates(program, study):
    """Replay the three systematic draws. Keep only pattern counts and estimates."""
    estimates = []
    n = study["sample"]
    for law, seed in zip(program["law"], study["seeds"], strict=True):
        rng = np.random.default_rng(seed)
        counts = []
        for q in np.asarray(law):
            order = rng.permutation(64)
            cumulative = np.cumsum(q[order])
            cumulative[-1] = 1.0
            points = (np.arange(n) + rng.uniform()) / n
            indices = order[np.searchsorted(cumulative, points, side="right")]
            # Shuffling consumes random numbers before the next age band.
            rng.shuffle(indices)
            counts.append(np.bincount(indices, minlength=64))
        estimates.append(np.array(counts) @ ENDPOINTS * 100 / n)
    np.testing.assert_allclose(estimates, program["rates"], rtol=0, atol=1e-9)
    return np.mean(estimates, axis=0)


def losses(study, exact=False):
    """Average estimates before taking errors. Keep both count thresholds."""
    result = {}
    require(study["sample"] == 30000 and len(set(study["seeds"])) == 3, "Sample or seeds")
    for key, program in study["programs"].items():
        laws = np.asarray(program["law"])
        require(laws.shape == (3, 3, 64) and np.all(laws >= 0), f"Invalid law: {key}")
        np.testing.assert_allclose(laws.sum(axis=-1), 1, rtol=0, atol=1e-12)
        for law in laws:
            np.testing.assert_allclose(100 * law @ PATTERNS, study["singles"], rtol=0, atol=1e-8)
        estimate = 100 * laws.mean(axis=0) @ ENDPOINTS if exact else rates(program, study)
        error = np.abs(estimate - study["ref"])
        result[key] = (error[:, :15].mean(), error[:, 15:].mean(),
                       error[:, 15].mean(), error[:, 16].mean())
    return result


def assign(errors, pair_model, count_model):
    """Each task has half the weight, regardless of the number of endpoints."""
    pair = errors[pair_model][0]
    count, two, three = errors[count_model][1:]
    return np.array([pair, count, (pair + count) / 2, two, three])


def summarize(panels):
    return {
        "panels": panels,
        "mean": {key: np.mean([panel[key] for panel in panels], axis=0).tolist()
                 for key in panels[0]},
    }


def evaluate(name, study, exact=False):
    errors = losses(study, exact)
    prefix = PREFIX[name]
    tags = {prefix + i + order for i in PANELS for order in ORDERS}
    require(set(study["menus"]) == tags, f"{name} display orders")
    require(set(study["picks"]) == {f"{tag}_{task}" for tag in tags for task in TASKS},
            f"{name} choices")
    panels = []
    switches = 0
    for i in PANELS:
        first = study["menus"][prefix + i + "1"]
        require(len(set(first)) == len(first) == 3, f"{name} candidate count")
        matched, swapped = [], []
        for shift, order in enumerate(ORDERS):
            tag = prefix + i + order
            menu = study["menus"][tag]
            require(menu == first[shift:] + first[:shift], f"Invalid rotation: {tag}")
            chosen = []
            for task in TASKS:
                pick = study["picks"][f"{tag}_{task}"]
                label = pick["choice"]
                require(label in ("A", "B", "C") and menu["ABC".index(label)] == pick["program"],
                        f"Invalid label: {name} {tag} {task}")
                chosen.append(pick["program"])
            a, b = chosen
            switches += int(a != b)
            matched.append(assign(errors, a, b))
            swapped.append(assign(errors, b, a))
        panel = {
            "matched": np.mean(matched, axis=0),
            "swapped": np.mean(swapped, axis=0),
            "uniform": np.mean([assign(errors, k, k) for k in first], axis=0),
            "oracle": assign(errors, min(first, key=lambda k: errors[k][0]),
                             min(first, key=lambda k: errors[k][1])),
        }
        if name == "NHIS":
            require(set(first) == {i + k for k in "XYZ"}, "NHIS candidate identities")
            panel.update(direct=assign(errors, i + "P", i + "C"),
                         rule=assign(errors, i + "M", i + "S"),
                         reuse_first=assign(errors, i + "X", i + "X"))
        else:
            family = {study["family"][k]: k for k in first}
            require(set(family) == {"single", "multi", "pairwise"}, "Family coverage")
            panel.update({f: assign(errors, k, k) for f, k in family.items()})
        panels.append({k: v.tolist() for k, v in panel.items()})
    return dict(summarize(panels), switches=switches)


def times(log):
    """Sum observed job costs. Average repeat orders for one decision per task."""
    expected = {i + k for i in PANELS for k in "PCMSXYZ"}
    expected.update(f"{i}{order}_{task}" for i in PANELS for order in ORDERS for task in TASKS)
    require(set(log) == expected, "Expected 42 design and 36 decision jobs")
    jobs = {k: np.array([v["seconds"], v["usd"], v["calls"]]) for k, v in log.items()}
    require(all(np.all(np.isfinite(x)) and np.all(x > 0) and x[2] in (1, 2)
                for x in jobs.values()), "Invalid job measurements")
    require(sum(x[2] for x in jobs.values()) == 79, "Missing or repeated call")
    panels = []
    for i in PANELS:
        decisions = np.mean([jobs[i + o + "_pairs"] + jobs[i + o + "_count"]
                             for o in ORDERS], axis=0)
        pool = jobs[i + "X"] + jobs[i + "Y"] + jobs[i + "Z"]
        costs = dict(direct=jobs[i + "P"] + jobs[i + "C"], rule=jobs[i + "M"] + jobs[i + "S"],
                     reuse_first=jobs[i + "X"], matched=pool + decisions,
                     selection=decisions / 2, pool=pool)
        panels.append({k: v.tolist() for k, v in costs.items()})
    return dict(summarize(panels), total_usd=float(sum(x[1] for x in jobs.values())))


def compare(actual, expected, path="stats"):
    """Check every panel and summary against the frozen release with float tolerance."""
    if isinstance(expected, dict):
        require(actual.keys() == expected.keys(), f"Unexpected keys at {path}")
        for key, value in expected.items():
            compare(actual[key], value, f"{path}.{key}")
    elif isinstance(expected, list) and expected and isinstance(expected[0], dict):
        for i, (left, right) in enumerate(zip(actual, expected, strict=True)):
            compare(left, right, f"{path}[{i}]")
    else:
        np.testing.assert_allclose(actual, expected, atol=1e-9, rtol=0, err_msg=path)


def outcomes(summary, policy, baseline):
    diff = np.array([p[policy][2] - p[baseline][2] for p in summary["panels"]])
    return int((diff < -1e-12).sum()), int((abs(diff) <= 1e-12).sum()), int((diff > 1e-12).sum())


def report(results):
    for name in PREFIX:
        summary = results[name]["sample"]
        print(f"\n{name} 2024   {summary['switches']}/18 choices changed across tasks")
        print("  Policy          pairs   counts   combined   >=2     >=3   (MAE, pp)")
        for policy, values in summary["mean"].items():
            print(f"  {policy:14s}" + "".join(f"{v:8.3f}" for v in values))
        comparisons = ([("matched", "direct"), ("reuse_first", "direct")] if name == "NHIS"
                       else [("matched", "swapped")])
        for policy, baseline in comparisons:
            wins, ties, losses = outcomes(summary, policy, baseline)
            print(f"  {policy} vs {baseline}: {wins} wins, {ties} ties, {losses} losses")
    t = results["times"]
    print("\nNHIS 2024  Mean job totals for both tasks")
    for policy in ("direct", "reuse_first", "rule", "matched"):
        seconds, usd, _ = t["mean"][policy]
        print(f"  {policy:14s} {seconds:6.1f} s   USD {usd:.4f}")
    direct = np.asarray(t["mean"]["direct"])
    reductions = 1 - np.asarray(t["mean"]["reuse_first"]) / direct
    print(f"  Shared vs separate: {reductions[0]:.1%} less summed job time, "
          f"{reductions[1]:.1%} lower estimated charges.")
    print(f"  Estimated charges for all 79 calls: USD {t['total_usd']:.2f}.")


def main():
    studies = read("studies")
    requests = read("requests")
    require(studies.keys() == PREFIX.keys(), "Survey coverage")
    require(requests["nhis"].keys() == studies["NHIS"]["picks"].keys(), "NHIS requests")
    other = set(studies["BRFSS"]["picks"]) | set(studies["NSCH"]["picks"])
    require(requests["other"].keys() == other, "BRFSS and NSCH requests")
    results = {name: {"sample": evaluate(name, study), "exact": evaluate(name, study, True)}
               for name, study in studies.items()}
    results["times"] = times(read("jobs"))
    compare(results, read("stats"))
    report(results)
    OUTPUT.parent.mkdir(exist_ok=True)
    OUTPUT.write_text(json.dumps(results, indent=2, allow_nan=False) + "\n",
                      encoding="utf-8", newline="\n")
    print("Verified sampled and exact results, choices and job accounting. Wrote outputs/reuse.json.")


if __name__ == "__main__":
    main()
