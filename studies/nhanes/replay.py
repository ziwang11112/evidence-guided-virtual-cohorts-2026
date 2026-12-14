"""Verify the archived prompts and replay the NHANES comparisons offline."""

import csv
import hashlib
import json
from pathlib import Path

import numpy as np

from scoring import GROUPS, MARKERS, OUTCOMES, PREDICTORS, independent_count

ROOT = Path(__file__).resolve().parent
SEEDS = (133021, 133023, 133027)
PROGRAMS = tuple(f"V{arm}{i}2" for arm in "RST" for i in range(6))


def require(condition, message):
    if not condition:
        raise ValueError(message)


def read(name):
    return (ROOT / name).read_text(encoding="utf-8")


def canonical(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def check_requests():
    """Recover 36 archived user prompts without importing model-generated code."""
    hashes = json.loads(read("prompts/hashes.json"))
    feedback = json.loads(read("prompts/feedback.json"))
    evidence = read("prompts/evidence.txt")
    for final in PROGRAMS:
        draft = final[:3] + "1"
        prefix = read(f"prompts/{final[1]}.txt")
        first = f"{prefix}\n\n<article>\n{evidence}\n</article>"
        response = read(f"programs/{draft}.txt")
        revision = "direct" if final[1] == "R" else "design"
        last = (
            f"{first}\n\nYour previous delivery:\n<draft>\n{response}\n</draft>\n"
            "Execution report on your delivery:\n"
            + canonical(feedback[final]) + "\n" + read(f"prompts/revision-{revision}.txt")
        )
        for key, prompt in ((draft, first), (final, last)):
            require(hashlib.sha256(canonical(prompt).encode()).hexdigest() == hashes["request"][key],
                    f"Prompt mismatch for {key}")
            listing = read(f"programs/{key}.txt")
            require(hashlib.sha256(listing.encode()).hexdigest() == hashes["response"][key],
                    f"Listing mismatch for {key}")


def records(filename):
    return list(csv.DictReader(read("data/" + filename).splitlines()))


def load_draws():
    def index(filename):
        rows = records(filename)
        lookup = {(row["key"], int(row["seed"])): row for row in rows}
        needed = {(p[:3] + s, seed) for p in PROGRAMS for seed in SEEDS for s in "12"}
        require(len(rows) == len(lookup) and set(lookup) == needed, f"Draw mismatch in {filename}")
        return lookup

    draws, pairs = index("draw_estimates.csv"), index("block_draws.csv")
    for (program, seed), row in draws.items():
        require(row["arm"] == program[1] and row["stage"] == program[-1], f"Bad key {program}")
        require(sum(float(row[f"{g}_size"]) for g in GROUPS) == 4172, f"Bad size {program}")
        row.update(pairs[program, seed])
        for g in GROUPS:
            rates = [float(row[f"{g}_one_{m}"]) / 100 for m in MARKERS]
            product = independent_count(rates)
            for k in (2, 3):
                np.testing.assert_allclose(100 * product[k:].sum(), float(row[f"{g}_p{k}"]),
                                           atol=1e-10, rtol=0)
    return draws


def main():
    check_requests()
    draws = load_draws()
    ref = {r["feature"]: float(r["measured"]) for r in records("measured.csv")}

    def means(cols):
        # First average over draws for a program. Only then take absolute errors.
        return np.array([
            [[float(draws[p, s][c]) for c in cols] for s in SEEDS] for p in PROGRAMS
        ]).mean(axis=1)

    def values(name):
        return means([f"{g}_{name}" for g in GROUPS])

    def error(pred, target):
        return np.abs(pred - target).mean(axis=1)

    def report(title, control, joint, places):
        print(f"{title:<24} {control.mean():8.{places}f} {joint.mean():8.{places}f}"
              f" {np.sum(joint < control):6}/18")

    print("Verified 36 prompts and listings. Reporting 18 final programs, three seeds each.")
    print("Mean absolute errors        Control    Joint  Closer")
    three = np.array([ref[f"{g}_n3"] for g in GROUPS])
    two = np.array([ref[f"{g}_n2"] for g in GROUPS])
    m3 = np.stack([error(values(name), three) for name in ("p3", "bridge", "blocks", "n3")])
    m2 = np.stack([error(values(name), two) for name in ("p2", "n2")])
    for name, control in zip((">=3, independent (pp)", ">=3, one pair (pp)", ">=3, two pairs (pp)"), m3):
        report(name, control, m3[-1], 2)
    report(">=2, independent (pp)", *m2, 2)
    np.testing.assert_allclose(m3.mean(axis=1), [5.98, 4.46, 4.23, 2.29], atol=0.005, rtol=0)
    np.testing.assert_allclose(m2.mean(axis=1), [2.61, 4.56], atol=0.005, rtol=0)
    require((np.diff(m3, axis=0) < 0).all() and (m2[0] < m2[1]).all(), "Screening order")

    # Errors for exactly two and at least three sum to the error for at least two.
    def components(prefix):
        upper = values(prefix + "3") - three
        total = values(prefix + "2") - two
        return np.stack([total - upper, upper, total])

    a, b = components("p"), components("n")
    require([(x[0] * x[1] < 0).sum() for x in (a, b)] == [105, 42], "Cancellation counts")
    closer = np.abs(b) < np.abs(a)
    require(closer[1].sum() == 94 and closer[2].sum() == 21, "Program-by-group comparisons")
    require((closer[0] & closer[1] & (np.abs(b[2]) > np.abs(a[2]))).sum() == 62, "Reversals")

    terms = [f"{y}_{x}" for x in PREDICTORS for y in OUTCOMES]
    coeff = [f"b_{t}" for t in terms]
    target = np.array([ref[c] for c in coeff])
    control = np.abs(means([f"c_{t}" for t in terms]) - target)
    joint = np.abs(means(coeff) - target)
    report("24 adjusted slopes", control.mean(axis=1), joint.mean(axis=1), 3)
    np.testing.assert_allclose([control.mean(), joint.mean()], [0.079, 0.041], atol=0.0005, rtol=0)
    require((joint.mean(axis=1) < control.mean(axis=1)).all(), "Program-level regression MAE")
    require((joint.mean(axis=0) < control.mean(axis=0)).sum() == 13, "Slope-level comparisons")
    for i, name in enumerate(PREDICTORS):
        cols = slice(i * len(OUTCOMES), (i + 1) * len(OUTCOMES))
        report(f"  {name}", control[:, cols].mean(axis=1), joint[:, cols].mean(axis=1), 3)

    # Sensitivity to resampling reference participants, holding all generated estimates fixed.
    boot = np.array([[float(r[f"{g}_n3"]) for g in GROUPS] for r in records("boot.csv")])
    require(boot.shape == (2000, 6), "Expected 2,000 reference resamples")
    delta = (np.abs(boot[:, None] - values("p3")) - np.abs(boot[:, None] - values("n3"))).mean((1, 2))
    lo, hi = np.quantile(delta, [0.025, 0.975])
    np.testing.assert_allclose([lo, hi], [2.38, 4.62], atol=0.005, rtol=0)
    print(f"Middle 95% of >=3 MAE reductions across reference resamples: {lo:.2f} to {hi:.2f} pp.")


if __name__ == "__main__":
    main()
