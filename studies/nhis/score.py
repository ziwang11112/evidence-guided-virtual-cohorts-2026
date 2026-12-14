"""Original NHIS scoring functions. Acquisition and local file locks omitted."""

import csv
from pathlib import Path

import numpy as np

R = Path(__file__).resolve().parent / "data"
ARMS = "GAB"
BLOCKS = range(12)
SEEDS = (143021, 143023, 143027)
CELLS = ("M18", "M45", "M65", "F18", "F45", "F65")
OUTCOMES = tuple("ABCD")
FEATURES = OUTCOMES + tuple("i" + k for k in OUTCOMES)
REPS, BOOT_SEED, TOL = 20_000, 143031, 1e-12


def read_rows(name):
    with (R / name).open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def encode(draws, choices):
    replicas = {(b, a, s): None for b in BLOCKS for a in ARMS for s in SEEDS}
    votes = {(b, p, r): "" for b in BLOCKS for p in ARMS for r in (0, 1)}
    seen = set()
    for row in draws:
        key = int(row["block"]), row["arm"], int(row["seed"])
        if key not in replicas or key in seen or row["ok"] not in ("0", "1"):
            raise ValueError(f"Invalid draw key or flag {key}")
        seen.add(key)
        if row["ok"] == "1":
            x = np.array([[float(row[f"{c}_{k}"]) for k in FEATURES] for c in CELLS])
            if not ((x >= -TOL) & (x <= 100 + TOL)).all():
                raise ValueError(f"Invalid successful draw {key}")
            replicas[key] = x
    seen.clear()
    for row in choices:
        key = int(row["block"]), row["priority"], int(row["rotation"])
        if key not in votes or key in seen or row["choice"] not in ("", *ARMS):
            raise ValueError(f"Invalid choice {key}")
        seen.add(key)
        votes[key] = row["choice"]
    return replicas, votes


def behavior(votes, blocks):
    """Compare orders within priority and priorities within order."""
    result = {}
    for p in ARMS:
        picks = [votes[b, p, r] for b in blocks for r in (0, 1)]
        pairs = [(votes[b, p, 0], votes[b, p, 1]) for b in blocks]
        paired = [i == j for i, j in pairs if i and j]
        result[p] = dict(
            counts={a: picks.count(a) for a in ARMS},
            n_pairs=len(paired),
            agreements=sum(paired),
            agreement=sum(paired) / len(paired) if paired else None,
        )
    for p, q in (("A", "B"), ("A", "G"), ("B", "G")):
        pairs = [(votes[b, p, r], votes[b, q, r]) for b in blocks for r in (0, 1)]
        different = [i != j for i, j in pairs if i and j]
        result[p + "_vs_" + q] = dict(
            n_pairs=len(different),
            switches=sum(different),
            switch_rate=sum(different) / len(different) if different else None,
        )
    return result


def coverage(replicas, votes, estimates, complete, selected):
    bad = [k for k, v in replicas.items() if v is None]
    unchosen = [k for k, v in votes.items() if not v]
    return dict(
        draws_expected=len(replicas),
        draws_valid=len(replicas) - len(bad),
        failed_or_missing_draws=bad,
        choices_expected=len(votes),
        choices_valid=len(votes) - len(unchosen),
        failed_or_missing_choices=unchosen,
        programs_expected=len(BLOCKS) * len(ARMS),
        programs_valid=len(estimates),
        blocks_expected=len(BLOCKS),
        program_blocks=complete,
        selection_blocks=selected,
        all_valid_pairs=behavior(votes, BLOCKS),
        paired_selection=behavior(votes, selected),
    )


def analyze(replicas, votes, measured):
    truth = np.array([[measured[f"{c}_{k}"] for k in OUTCOMES] for c in CELLS])
    estimates, losses, programs = {}, {}, []
    for b in BLOCKS:
        for arm in ARMS:
            xs = [replicas[b, arm, s] for s in SEEDS]
            if any(x is None for x in xs):
                continue
            # Average estimates before taking absolute errors, including for controls.
            x = estimates[b, arm] = np.mean(xs, axis=0)
            loss = np.abs(x - np.tile(truth, 2)).mean(axis=0)
            losses[b, arm], losses[b, "i" + arm] = np.split(loss, 2)
            programs.append(dict(block=b, arm=arm, **dict(zip(FEATURES, loss))))
    complete = [b for b in BLOCKS if all((b, a) in estimates for a in ARMS)]
    selected = [b for b in complete if all(votes[b, p, r] for p in ARMS for r in (0, 1))]
    for b in selected:
        # Randomization averages losses, never synthetic records or predictions.
        losses[b, "U"] = np.mean([losses[b, a] for a in ARMS], axis=0)
        for p in ARMS:
            losses[b, "s" + p] = np.mean([losses[b, votes[b, p, r]] for r in (0, 1)], axis=0)

    cells = []
    if complete:
        for arm in ARMS:
            x = np.stack([estimates[b, arm] for b in complete])
            for j, cell in enumerate(CELLS):
                for k, feature in enumerate(FEATURES):
                    target = truth[j, k % 4]
                    z = x[:, j, k]
                    cells.append(
                        dict(
                            arm=arm,
                            cell=cell,
                            feature=feature,
                            n=len(z),
                            measured=target,
                            estimate=z.mean(),
                            bias=z.mean() - target,
                            mae=np.mean(np.abs(z - target)),
                        )
                    )
    contrasts = []
    for subset, blocks in (("program", complete), ("selection", selected)):
        n = len(blocks)
        if not n:
            continue
        idx = np.random.default_rng(BOOT_SEED).integers(0, n, size=(REPS, n))
        for k, endpoint in enumerate(OUTCOMES):
            direct, opposite = ("A", "B") if endpoint in "AC" else ("B", "A")
            if subset == "program":
                pairs = [(a, "i" + a) for a in ARMS] + [(direct, "G"), (direct, opposite)]
            else:
                pairs = [("s" + direct, a) for a in ("U", "G", direct, "sG")]
                pairs.extend([("sG", "U"), ("sG", "G")])
            for intervention, comparator in pairs:
                primary = endpoint in "AB" and (intervention, comparator) in (("G", "iG"), (direct, "G"))
                x = np.array([losses[b, intervention][k] for b in blocks])
                y = np.array([losses[b, comparator][k] for b in blocks])
                delta = y - x
                lo, hi = np.quantile(delta[idx].mean(axis=1), [0.025, 0.975])
                contrasts.append(
                    dict(
                        subset=subset,
                        endpoint=endpoint,
                        intervention=intervention,
                        comparator=comparator,
                        primary=int(primary),
                        n=n,
                        intervention_mae=x.mean(),
                        comparator_mae=y.mean(),
                        gain=delta.mean(),
                        lo=lo,
                        hi=hi,
                        wins=int(sum(delta > TOL)),
                        ties=int(sum(np.abs(delta) <= TOL)),
                        losses=int(sum(delta < -TOL)),
                    )
                )
    return programs, cells, contrasts, coverage(replicas, votes, estimates, complete, selected)
