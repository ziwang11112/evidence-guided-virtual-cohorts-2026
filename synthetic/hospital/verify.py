"""Replay the six pairwise history prevalences from archived simulations."""
import gzip
import hashlib
import io
from itertools import combinations
from pathlib import Path

import numpy as np
import pandas as pd


ROOT = Path(__file__).resolve().parent
HX = ["INF_ANAM", "GB", "endocr_01", "ZSN_A"]
PAIRS = list(combinations(range(4), 2))
NAMES = [f"pair_{i}{j}" for i, j in PAIRS]


def check(ok, message):
    if not ok:
        raise ValueError(message)


def draw(record, fields):
    file = (ROOT / record.path).read_bytes()
    check(hashlib.sha256(file).hexdigest() == record.file_sha256, record.path)
    raw = gzip.decompress(file)
    check(hashlib.sha256(raw).hexdigest() == record.csv_sha256, record.path)
    df = pd.read_csv(io.BytesIO(raw))
    check(list(df) == ["row_id", *fields.field], "field names")
    check(np.array_equal(df.pop("row_id"), np.arange(1700)), "row order")
    check(np.isfinite(df.to_numpy(float)).all(), "unexpected nonnumeric value")
    df = df.replace(-999, np.nan)
    for f in fields.dropna(subset=["max_code"]).itertuples():
        check(df[f.field].dropna().isin(range(int(f.max_code) + 1)).all(), f.field)
    present = df[HX].dropna().to_numpy() > 0
    joint = np.array([100 * (present[:, i] & present[:, j]).mean() for i, j in PAIRS])
    rates = present.mean(axis=0)
    product = np.array([100 * rates[i] * rates[j] for i, j in PAIRS])
    np.testing.assert_allclose(joint, [getattr(record, c) for c in NAMES], rtol=0, atol=1e-9)
    return np.stack([joint, product])


def main():
    manifest = pd.read_csv(ROOT / "manifest.csv")
    fields = pd.read_csv(ROOT / "fields.csv")
    reference = pd.read_csv(ROOT / "references.csv").set_index("metric").loc[NAMES, "measured_percent"]
    expected = {(f"C{a}{i}2", a, n) for a in "RST" for i in range(6)
                for n in (131621, 131623, 131627)}
    check(len(manifest) == 54 and len(fields) == 54, "incomplete package")
    check(set(zip(manifest.program, manifest.arm, manifest.seed)) == expected, "jobs")
    check({p.relative_to(ROOT).as_posix() for p in (ROOT / "tables").iterdir()}
          == set(manifest.path), "table inventory")
    print("Mean absolute error (percentage points)")
    errors = []
    for arm, subset in manifest.groupby("arm"):
        programs = []
        for _, group in subset.groupby("program"):
            programs.append(np.mean([draw(r, fields) for r in group.itertuples()], axis=0))
        err = np.abs(np.stack(programs) - reference.to_numpy())
        errors.extend(err)
        joint, product = err.mean(axis=(0, 2))
        print(f"{arm}   joint {joint:.2f}   product {product:.2f}")
    joint, product = np.mean(errors, axis=(0, 2))
    print(f"All joint {joint:.2f}   product {product:.2f}")
    print("Verified 54 synthetic tables and 324 estimates.")


if __name__ == "__main__":
    main()
