"""Recompute 2023 pair and count errors from the earlier BRFSS and NSCH simulations."""

import csv
import gzip
import hashlib
import io
from itertools import combinations
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent


def rows(file):
    with file.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def require(test, label):
    if not test:
        raise ValueError(label)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def main():
    known = rows(HERE.parent / "survey_references.csv")
    scores = rows(HERE / "scores.csv")
    manifest = rows(HERE / "manifest.csv")
    fields = rows(HERE.parent / "survey_fields.csv")
    require(len(manifest) == 90 and len(scores) == 30, "Inventory")
    require({str(p.relative_to(HERE).as_posix()) for p in HERE.rglob("*.csv.gz")} ==
            {r["path"] for r in manifest}, "Unexpected file")
    errors = []
    for model in scores:
        study, name = model["survey"], model["design"]
        items = [f["field"] for f in fields if f["survey"] == study]
        endpoints = ["+".join(pair) for pair in combinations(items, 2)] + ["at_least_2", "at_least_3"]
        base = [r for r in known if r["survey"] == study]
        ages = list(dict.fromkeys(r["age_band"] for r in base))
        ref = {(r["age_band"], r["endpoint"]): float(r["reference_pct"]) for r in base}
        target = np.array([[ref[a, ep] for ep in endpoints] for a in ages])
        draws = [r for r in manifest if (r["survey"], r["design"]) == (study, name)]
        require(len(draws) == len({d["seed"] for d in draws}) == 3, name)
        stats = []
        for row in draws:
            pack = (HERE / row["path"]).read_bytes()
            raw = gzip.decompress(pack)
            require(digest(pack) == row["file_sha256"] and digest(raw) == row["csv_sha256"], row["path"])
            frame = pd.read_csv(io.BytesIO(raw))
            require(list(frame) == ["age_band"] + items, "Fields")
            require(frame.shape == (90000, 7) and frame.iloc[:, 1:].isin([0, 1]).all().all(), "Shape and codes")
            np.testing.assert_array_equal(frame["age_band"], np.repeat(ages, 30000))
            a = np.ascontiguousarray(frame[items].to_numpy(dtype="uint8")).reshape(3, 30000, 6)
            buf = io.BytesIO()
            np.save(buf, a, allow_pickle=False)
            require(digest(buf.getvalue()) == row["npy_sha256"], "Original array")
            rates = [(a[:, :, i] * a[:, :, j]).mean(axis=1) for i, j in combinations(range(6), 2)]
            rates.extend((a.sum(axis=2) >= k).mean(axis=1) for k in (2, 3))
            stats.append(np.array(rates).T * 100)
        e = np.abs(np.mean(stats, axis=0) - target)
        computed = [e[:, :15].mean(), e[:, 15].mean(), e[:, 16].mean()]
        expected = [float(model[key]) for key in ("pairs", "two_plus", "three_plus")]
        np.testing.assert_allclose(computed, expected, atol=1e-9, rtol=0)
        errors.extend(np.abs(np.array(computed) - expected))
    print(f"Checked 90 earlier draws and 90 MAEs. Largest difference {max(errors):.3g} pp.")


if __name__ == "__main__":
    main()
