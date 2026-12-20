"""Check the adaptation manifest or re-score the complete synthetic tables offline."""
import argparse
import csv
import gzip
import hashlib
import io
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent


def require(check, context):
    if not check:
        raise ValueError(context)


def read(path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--root", type=Path, default=HERE.parents[1],
                     help="repository root containing studies and synthetic")
    cli.add_argument("--rows", action="store_true", help="also verify files and recompute 30 statistics per table")
    args = cli.parse_args()
    root = args.root.resolve()
    if args.rows:
        sys.path.insert(0, str(root / "studies/nhanes"))
        from scoring import analyze
        import numpy as np
        import pandas as pd

    fields = [r["field"] for r in read(root / "synthetic/nhanes/nhanes_60_fields.csv")]
    require(len(fields) == 60 and len(set(fields)) == 60, "field dictionary")
    digest = lambda data: hashlib.sha256(data).hexdigest()
    records = read(HERE / "manifest.csv")
    require(len(records) == len(set(r["csv_sha256"] for r in records)) == 321, "manifest coverage")
    reference = {}
    key = lambda r: (r["draft"], r["program"], r["seed"])
    for name, n in (("editing", 216), ("selection", 105)):
        outcomes = read(root / f"studies/adaptation/data/{name}.csv")
        reference[name] = {key(r): r for r in outcomes}
        require(len(outcomes) == len(reference[name]) == n, f"{name} coverage")
    worst = 0.0
    mismatches = 0
    for entry in records:
        study = entry["study"]
        draft, model, seed = key(entry)
        summary = reference[study].pop(key(entry))
        filename = entry["path"]
        require(filename == f"{study}/synthetic_{int(draft):02d}_{model}_{seed}.csv.gz", "file name")
        require(re.fullmatch(r"(?:selection|editing)/synthetic_\d{2}_[A-Z]{1,2}_\d{6}\.csv\.gz", filename), "path")
        require(entry["rows"] == "4172" and entry["fields"] == "60", "shape declaration")
        for label in ("gz_sha256", "csv_sha256"):
            require(re.fullmatch("[a-f0-9]{64}", entry[label]), label)
        if not args.rows:
            continue
        packed = (HERE / filename).read_bytes()
        require(len(packed) == int(entry["bytes"]) and digest(packed) == entry["gz_sha256"], filename)
        data = gzip.decompress(packed)
        require(digest(data) == entry["csv_sha256"], filename)
        frame = pd.read_csv(io.BytesIO(data), float_precision="round_trip")
        require(frame.shape == (4172, 61) and list(frame) == ["row_id"] + fields, "schema")
        require(np.array_equal(frame.row_id, np.arange(4172)), "local row index")
        numbers = frame[fields].to_numpy(dtype=float)
        require(np.isfinite(numbers).all(), "nonfinite entry")
        require(np.isin(numbers[:,0], np.arange(20,80)).all() and np.isin(numbers[:,1], (1,2)).all(), "age or sex")
        require(np.isin(numbers[:,2], (1,2,3,4,6,7)).all() and np.isin(numbers[:,3], (1,2,3,4,5)).all(), "race or education")
        require(np.isin(numbers[:,4:26], (0,1)).all(), "binary fields")
        diff = abs(frame.BMXWT / (frame.BMXHT / 100)**2 - frame.BMXBMI)
        if study == "editing":
            mismatches += int((diff > .5).sum())
        else:
            require(diff.max() < 1e-8, "weight identity")
        estimates = analyze(frame)
        names = [c for c in summary if c.endswith("_n3") or c.startswith("b_")]
        require(len(names) == 30, "endpoint count")
        error = max(abs(float(summary[k]) - estimates[k]) for k in names)
        require(error <= 1e-8, f"agreement for {filename}")
        worst = max(worst, error)

    require(not any(reference.values()), "unused aggregate results")
    print("321 archived program and seed combinations matched the aggregate reports.")
    if args.rows:
        print(f"Verified 321 tables, 9,630 estimates. Largest absolute difference {worst:.3g}.")
        print(f"Editing rows with BMI discrepancy above 0.5: {mismatches} of {216 * 4172}.")
    else:
        print("No row files checked. Use --rows with the optional data directories.")


if __name__ == "__main__":
    main()
