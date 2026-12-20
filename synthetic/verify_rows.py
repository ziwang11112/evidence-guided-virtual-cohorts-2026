"""Recompute the primary results from the released synthetic rows, offline."""
from collections import defaultdict
from itertools import combinations
from pathlib import Path
import csv
import gzip
import hashlib
import io
import json
import sys

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
N = ROOT / "studies" / "nhanes"
sys.path.insert(0, str(N))
from scoring import analyze, GROUPS

PATTERNS = ((np.arange(64)[:, None] >> np.arange(5, -1, -1)) & 1).astype("uint8")
PAIRS = list(combinations(range(6), 2))


def check(ok, description):
    if not ok:
        raise ValueError(description)


def records(path):
    with path.open(encoding="utf-8-sig", newline="") as fh:
        return list(csv.DictReader(fh))


def digest(data):
    return hashlib.sha256(data).hexdigest()


def sample(mass, seed):
    """Original systematic sampler in the canonical item order, one stratum at a time."""
    rng = np.random.default_rng(seed)
    for probabilities in np.asarray(mass):
        check(np.all(probabilities >= 0) and abs(probabilities.sum()-1) < 1e-9, "Non-normalized model")
        order = rng.permutation(64)
        cdf = probabilities[order].cumsum()
        cdf[-1] = 1.
        draws = order[np.searchsorted(cdf, (np.arange(30000) + rng.uniform()) / 30000, side="right")]
        rng.shuffle(draws)
        yield PATTERNS[draws]


def read_csv(row):
    path = HERE / row["path"]
    data = path.read_bytes()
    check(digest(data) == row["file_sha256"], path.name)
    raw = gzip.decompress(data)
    check(digest(raw) == row["csv_sha256"], path.name)
    frame = pd.read_csv(io.BytesIO(raw), float_precision="round_trip")
    check(frame.shape == (int(row["rows"]), int(row["fields"]) + 1), path.name)
    return frame


def surveys(entries):
    labels = defaultdict(list)
    for row in records(HERE / "survey_fields.csv"):
        labels[row["survey"]].append(row["field"])
    models = json.loads((HERE / "survey_models.json").read_bytes())
    expected = records(ROOT / "studies/factorial/scores.csv")
    ref = {(r["survey"], r["age_band"], r["endpoint"]): float(r["reference_pct"])
           for r in records(HERE / "survey_references.csv")}
    hist = {(r["program"], int(r["seed"]), r["age_band"]): [int(r[f"n_{i:06b}"]) for i in range(64)]
            for r in records(HERE / "survey_counts.csv")}
    check(len(models) == len(expected) == 96 and len(entries) == 288 and len(hist) == 864, "Survey coverage")
    scores = defaultdict(list)
    for row in entries:
        job, seed = row["program"], int(row["seed"])
        study = job.split("_")[0]
        table = read_csv(row)
        check(list(table) == ["age_band"] + labels[study], "Column order")
        model = models[job]
        regenerated = list(sample(model["mass"], seed))
        a = table.iloc[:, 1:].to_numpy().reshape(3, 30000, 6)
        # First compare all positions to the resampled data, then reconstruct the original NPY.
        np.testing.assert_array_equal(a, regenerated)
        buf = io.BytesIO()
        np.save(buf, np.ascontiguousarray(a, dtype="uint8"), allow_pickle=False)
        check(digest(buf.getvalue()) == row["frozen_sha256"], "Original NPY mismatch")
        out = []
        for idx, age in enumerate(model["age_bands"]):
            check((table.age_band.iloc[idx*30000:(idx+1)*30000] == age).all(), "Age group")
            group = a[idx]
            bins = np.bincount(group @ np.array([32,16,8,4,2,1]), minlength=64)
            np.testing.assert_array_equal(bins, hist[job, seed, age])
            rates = [np.mean(group[:, i] * group[:, j]) for i,j in PAIRS]
            rates.extend(np.mean(group.sum(1) >= limit) for limit in (2,3))
            out.append(np.array(rates) * 100)
        scores[job].append(out)
    means = defaultdict(list)
    for row in expected:
        s, arm = row["study"], row["arm"]
        job = f"{s}_{int(row['block']):02d}_{arm}"
        check(len(scores[job]) == 3, job)
        names = [labels[s][i] + "+" + labels[s][j] for i,j in PAIRS] + ["at_least_2", "at_least_3"]
        target = np.array([[ref[s, age, k] for k in names] for age in models[job]["age_bands"]])
        err = abs(np.mean(scores[job], axis=0) - target)
        values = [err[:, :15].mean(), err[:, 15:].mean(), err[:, 15].mean(), err[:, 16].mean()]
        np.testing.assert_allclose(values, [float(row[x]) for x in ("pair","count","two","three")], atol=1e-10, rtol=0)
        means[s, arm].append(values[:2])
    print("Full rows and resampled draws agree. Recomputed 384 errors across 96 programs.")
    print("Survey   Arm    Pair MAE    Count MAE (percentage points)")
    for (study, arm), values in sorted(means.items()):
        pair, count = np.mean(values, axis=0)
        print(f"{study:<9}{arm:<5} {pair:9.4f} {count:10.4f}")


def nhanes(entries):
    recorded = defaultdict(dict)
    for file in ["draw_estimates.csv","block_draws.csv"]:
        for r in records(N / "data" / file):
            recorded[r["key"], int(r["seed"])].update(r)
    target = {t["feature"]: float(t["measured"]) for t in records(N / "data/measured.csv")}
    keys = [f"V{a}{j}2" for a in "RST" for j in range(6)]
    expected = {(k,s) for k in keys for s in (133021,133023,133027)}
    check(len(entries) == 54 and {(r['program'],int(r['seed'])) for r in entries} == expected, "Final draw set")
    fields = list(json.loads((N / "data/SCHEMA.json").read_bytes())["labels"])
    values = defaultdict(list)
    conflicts = 0
    for row in entries:
        job, seed = row["program"], int(row["seed"])
        table = read_csv(row)
        check(row["csv_sha256"] == row["frozen_sha256"], "Original CSV mismatch")
        check(list(table) == ["row_id"] + fields and len(table) == 4172, "NHANES column order")
        check(np.array_equal(table.row_id, np.arange(4172)) and np.isfinite(table.values).all(), "Row check")
        conflicts += int((table.LBDHDD > table.LBXTC).sum())
        item = analyze(table)
        check(len(item) == 118, "Statistic count")
        np.testing.assert_allclose(list(item.values()), [float(recorded[job,seed][k]) for k in item], atol=1e-8, rtol=0)
        values[job].append(item)
    check(conflicts == 14, "Unexpected number of HDL > total records")
    print("54 tables, 118 statistics each. Retained HDL > total cholesterol rows:",conflicts)
    def score(cols):
        simulations = np.array([[[draw[k] for k in cols] for draw in values[j]] for j in keys]).mean(1)
        obs = np.array([target[k.replace("_p2","_n2").replace("_p3","_n3") if not k.startswith("c_") else "b_"+k[2:]] for k in cols])
        return np.abs(simulations-obs).mean(1)
    for limit in (3,2):
        independent,joint = [score([f"{g}_{tag}{limit}" for g in GROUPS]) for tag in "pn"]
        print(f"At least {limit}: MAE (pp) {independent.mean():.3f} vs {joint.mean():.3f}, joint closer in {sum(joint < independent)}/18")
    cols = [k for k in item if k.startswith("b_")]
    check(len(cols)==24,"Slope count")
    a,b = score(["c_"+k[2:] for k in cols]),score(cols)
    print(f"Standardized coefficient MAE: {a.mean():.4f} vs {b.mean():.4f}, joint closer in {sum(b < a)}/18")


if __name__ == "__main__":
    manifest = records(HERE / "manifest.csv")
    files = {p.relative_to(HERE).as_posix() for folder in ("nhanes", "surveys") for p in (HERE / folder).rglob("*.csv.gz")}
    check(len(files)==len(manifest)==342 and files=={r["path"] for r in manifest}, "Table inventory")
    check(len({(r["program"], r["seed"]) for r in manifest})==342, "Duplicate job and seed")
    surveys([r for r in manifest if r["path"].startswith("surveys/")])
    nhanes([r for r in manifest if r["path"].startswith("nhanes/")])
