"""NHIS 2024, post hoc test of link placement given the full count distribution.

Run python -B placement.py. Supply --out DIR to export all results. No network,
record-level inputs, model calls or changes to the archived distributions.
"""
from pathlib import Path
from itertools import combinations, permutations, product
import argparse
import csv
import json
import numpy as np

BASE = Path(__file__).resolve().parent
X = np.array(list(product((0, 1), repeat=6)))
K = X.sum(1)
H = np.eye(7)[K]
IJ = list(combinations(range(6), 2))
PAIR = np.array([X[:, i] * X[:, j] for i, j in IJ]).T
ORDER = np.array([X[:, p] @ (1 << np.arange(5, -1, -1)) for p in permutations(range(6))])
TOL = 1e-10
ROLES = "PCXYZMS"


def match(q, g):
    """All 720 reassigned laws in one age band. Fit in probability units."""
    if np.min(q) <= 0 or np.min(g) <= 0:
        raise ValueError("The placement comparison requires positive laws.")
    prior = g * (q / g)[ORDER]
    counts, singles = q @ H, q @ X
    # Given all count masses, the sixth margin follows from the first five.
    y = X[:, :5].astype(float)
    beta = np.zeros((720, 5))
    two = (y[:, :, None] * y[:, None, :]).reshape(64, 25)
    by_k = (H[:, :, None] * y[:, None, :]).reshape(64, 35)
    for _ in range(100):
        logw = np.log(prior) + beta @ y.T
        w = np.exp(logw - logw.max(axis=1, keepdims=True))
        w *= (counts / (w @ H))[:, K]
        residual = w @ X - singles
        if np.max(np.abs(residual)) < 1e-12:
            break
        first = (w @ by_k).reshape(-1, 7, 5)
        hessian = (w @ two).reshape(-1, 5, 5)
        hessian -= np.einsum("pki,pkj,k->pij", first, first, 1 / counts)
        step = np.linalg.solve(hessian, residual[:, :5, None])[:, :, 0]
        beta -= step / np.maximum(1, abs(step).max(axis=1, keepdims=True))
    else:
        raise ArithmeticError("Failed to restore margins")
    np.testing.assert_allclose(w[0], q, atol=1e-11, rtol=0)
    np.testing.assert_allclose(w @ H - counts, 0, atol=1e-12, rtol=0)
    np.testing.assert_allclose(w @ X - singles, 0, atol=1e-12, rtol=0)
    pairs = w @ PAIR
    np.testing.assert_allclose(pairs.sum(1), q @ (K * (K - 1) / 2), atol=1e-11, rtol=0)
    return 100 * pairs


def project(law, anchor):
    return np.stack([match(q, g) for q, g in zip(law, anchor, strict=True)], axis=1)


def describe(err):
    rank = 1 + int(np.sum(err < err[0] - TOL))
    ties = int(np.sum(abs(err - err[0]) <= TOL))
    return rank, ties


def score(study):
    raw = {k: np.asarray(v["law"]) for k, v in study["programs"].items()}
    if set(raw) != {str(i)+r for i in range(1, 7) for r in ROLES}:
        raise ValueError("Unexpected program IDs")
    g = raw["1S"].mean(0)
    for k, a in raw.items():
        if a.shape != (3, 3, 64) or not np.isfinite(a).all():
            raise ValueError(k)
        np.testing.assert_allclose(a.sum(2), 1, atol=1e-11, rtol=0)
        np.testing.assert_allclose(100 * (a @ X) - study["singles"], 0, atol=1e-8, rtol=0)
        if k[-1] == "S":
            np.testing.assert_allclose(a - g, 0, atol=1e-11, rtol=0)
    ref = np.asarray(study["ref"])[:, :15]
    control = np.abs(100 * (g @ PAIR) - ref).mean()
    rows, drops, pairs = [], [], []
    fields = study["fields"]
    for name in sorted(raw):
        a = raw[name]
        full = project(a.mean(0), g)
        per_seed = (sum(project(x, g) for x in a) / len(a)
                    if np.ptp(a, axis=0).max() > 1e-13 else full)
        errors = np.abs(full - ref).mean(axis=1)
        total = errors.mean(axis=1)
        rank, ties = describe(total)
        by_seed = abs(per_seed - ref).mean(axis=(1, 2))
        row = dict(program=name, role=name[-1], original=total[0], all_mean=total.mean(),
                   gain=total.mean()-total[0], rank=rank, ties=ties, gaussian=control,
                   seed_first_mean=by_seed.mean(), seed_first_rank=describe(by_seed)[0],
                   seed_first_ties=describe(by_seed)[1])
        rows.append(row)
        for j, (u, v) in enumerate(IJ):
            label = fields[u] + " + " + fields[v]
            sub = np.delete(errors, j, axis=1).mean(axis=1)
            drops.append(dict(program=name, omitted=label, gain=sub.mean()-sub[0],
                              rank=describe(sub)[0], ties=describe(sub)[1]))
            pairs.append(dict(program=name, pair=label, original=errors[0, j],
                              all_mean=errors[:, j].mean(), gain=errors[:, j].mean()-errors[0, j],
                              gaussian=np.abs(100*(g @ PAIR)[:, j]-ref[:, j]).mean()))
    return rows, drops, pairs


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--out", type=Path, help="write new CSVs for detailed audit")
    args = ap.parse_args()
    s = json.loads((BASE/"studies.json").read_text(encoding="utf-8"))["NHIS"]
    rows, drops, pairs = score(s)
    print("role    original    all_720    ranks (first through last tie)    wins vs Gaussian")
    for role in ROLES:
        sub = [r for r in rows if r["role"] == role]
        means = [np.mean([r[key] for r in sub]) for key in ("original", "all_mean")]
        ranks = [(r["rank"], r["rank"]+r["ties"]-1) for r in sub]
        wins = sum(int(r["original"] < r["gaussian"] - TOL) for r in sub)
        print(role, *[round(float(x), 6) for x in means], ranks, wins)
    if args.out:
        args.out.mkdir(exist_ok=True, parents=True)
        for key, data in [("programs", rows), ("omit_one", drops), ("pair_detail", pairs)]:
            with (args.out/(key+".csv")).open("w", newline="", encoding="utf-8") as f:
                writer = csv.DictWriter(f, fieldnames=list(data[0]))
                writer.writeheader()
                writer.writerows(data)


if __name__ == "__main__":
    main()
