"""Verify all 216 synthetic label-study tables. No survey records or API required."""
from collections import defaultdict
from itertools import combinations, product
from pathlib import Path
import argparse
import csv
import gzip
import hashlib
import io
import json

import numpy as np

BASE = Path(__file__).resolve().parent
LABELS = BASE / "labels"
BITS = np.array(list(product([0, 1], repeat=6)), dtype=np.uint8)
PAIRS = list(combinations(range(6), 2))
FLAGS = np.column_stack(
    [BITS[:, i] * BITS[:, j] for i, j in PAIRS]
    + [BITS.sum(1) >= value for value in (2, 3)]
)
SEEDS = [1912201, 1912203, 1912207]


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def read(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def check(valid, message):
    if not valid:
        raise ValueError(message)


def sample(model, seed):
    """Sample within each age band, in canonical numerical order."""
    rng = np.random.default_rng(seed)
    output = []
    for mass in np.asarray(model["mass"], dtype=float):
        check((mass > 0).all() and abs(mass.sum() - 1) < 1e-10, "Pattern probabilities")
        order = rng.permutation(64)
        cumulative = np.cumsum(mass[order])
        cumulative[-1] = 1.
        query = (np.arange(30000) + rng.uniform()) / 30000
        patterns = order[np.searchsorted(cumulative, query, side="right")]
        rng.shuffle(patterns)
        output.append(patterns)
    return np.stack(output)


def encode(model, indices):
    """Encode the original rows as a portable CSV and restore the binary array."""
    buf = io.BytesIO()
    np.save(buf, BITS[indices], allow_pickle=False)
    head = ("age_band," + ",".join(model["fields"]) + "\n").encode("ascii")
    chunks = [head]
    for age, band in zip(model["age_bands"], indices):
        options = np.asarray([(age + "," + ",".join(map(str, row)) + "\n").encode("ascii")
                              for row in BITS])
        chunks.append(options[band].tobytes())
    return b"".join(chunks), buf.getvalue()


def main(shared, export):
    models = json.loads((LABELS / "models.json").read_bytes())
    manifest = read(LABELS / "manifest.csv")
    expected = {r["job"]: r for r in read(LABELS / "scores.csv")}
    columns = defaultdict(list)
    for row in read(shared / "survey_fields.csv"):
        columns[row["survey"]].append(row["field"])
    ref = {(r["survey"], r["age_band"], r["endpoint"]): float(r["reference_pct"])
           for r in read(shared / "survey_references.csv")}
    jobs = {f"{s}_{block:02d}_{arm}" for s in columns for block in range(1, 7) for arm in "CIS"}
    check(set(models) == jobs == set(expected) and len(jobs) == 72, "Model coverage")
    check(len(manifest) == 216 and {(r["program"], int(r["seed"])) for r in manifest}
          == set(product(jobs, SEEDS)), "Draw coverage")
    estimates = defaultdict(list)
    for row in manifest:
        job, seed = row["program"], int(row["seed"])
        study = job.split("_")[0]
        model = models[job]
        check(model["fields"] == columns[study] and len(model["age_bands"]) == 3, job)
        path = Path("labels") / study / f"synthetic_labels_{job}_{seed}.csv.gz"
        check(path.as_posix() == row["path"] and row["rows"] == "90000" and row["fields"] == "6", job)
        indices = sample(model, seed)
        raw, array = encode(model, indices)
        check(digest(array) == row["frozen_sha256"], "Frozen NPY: " + str(path))
        check(digest(raw) == row["csv_sha256"], "Regenerated CSV: " + str(path))
        if export is not None:
            out = export / path
            out.parent.mkdir(parents=True, exist_ok=True)
            with out.open("xb") as stream:
                stream.write(gzip.compress(raw, compresslevel=5, mtime=0))
        else:
            zipped = (BASE / path).read_bytes()
            check(digest(zipped) == row["file_sha256"] and gzip.decompress(zipped) == raw,
                  "Released CSV: " + str(path))
        estimates[job].append(100 * FLAGS[indices].mean(axis=1))
    results = defaultdict(list)
    for job, model in models.items():
        study, _, arm = job.split("_")
        outcomes = ["+".join(p) for p in combinations(model["fields"], 2)] + ["at_least_2", "at_least_3"]
        truth = np.array([[ref[study, age, label] for label in outcomes] for age in model["age_bands"]])
        err = abs(np.mean(estimates[job], axis=0) - truth)
        exact = abs(100 * (np.array(model["mass"]) @ FLAGS) - truth)
        values = [err[:, :15].mean(), err[:, 15:].mean(), err[:, 15].mean(), err[:, 16].mean(),
                  exact[:, :15].mean(), exact[:, 15:].mean()]
        keys = ("pair", "count", "two", "three", "exact_pair", "exact_count")
        np.testing.assert_allclose(values, [float(expected[job][k]) for k in keys], atol=1e-10, rtol=0)
        results[study, arm].append(values[0])
    print("Regenerated" if export is not None else "Verified", "216 draws and 432 error summaries.")
    print("Mean pair MAE in percentage points")
    print("Survey     Correct       IDs    Reassigned")
    for study in sorted(columns):
        print(f"{study:<9}" + "".join(f"{np.mean(results[study, arm]):10.3f}" for arm in "CIS"))


def match_figure():
    """Check that the independent replay covers every matched block of Figure 3A."""
    def load(path):
        with path.open(encoding="utf-8-sig", newline="") as f:
            return list(csv.DictReader(f))
    here = Path(__file__).resolve().parent
    scores = {x["job"]: x for x in load(here / "labels/scores.csv")}
    blocks = load(here.parent / "studies/mechanism/matched.csv")
    used = set()
    for block in blocks:
        for arm in "CIS":
            job = f"{block['study']}_{int(block['block']):02}_{arm}"
            used.add(job)
            for endpoint in ("pair", "count"):
                np.testing.assert_allclose(float(scores[job][endpoint]), float(block[endpoint + "_" + arm]), atol=1e-10, rtol=0)
    if len(blocks) != 24 or used != set(scores):
        raise ValueError("Mismatch between label study and Figure 3A")
    print("Checked the 24 matched blocks in Figure 3A.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--shared", type=Path, default=BASE, help="Folder with survey_fields.csv and survey_references.csv")
    parser.add_argument("--export", type=Path, help="Regenerate tables in this directory instead of reading the supplied CSVs")
    args = parser.parse_args()
    main(args.shared, args.export)
    if args.export is None:
        match_figure()
