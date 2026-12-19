"""Reproduce the retrospective 2024 NHIS assignment results and Figure 17."""
import csv
import json
import math

from independent_ipf import fit
from placement import BASE, score
import numpy as np


def verify_csv(name, rows):
    with (BASE / name).open(encoding="utf-8", newline="") as stream:
        expected = list(csv.DictReader(stream))
    for computed, saved in zip(rows, expected, strict=True):
        assert saved.keys() == computed.keys()
        for key, value in computed.items():
            if isinstance(value, str):
                assert value == saved[key], (name, key)
            elif isinstance(value, int):
                assert value == int(saved[key]), (name, key)
            else:
                assert math.isclose(value, float(saved[key]), abs_tol=1e-8, rel_tol=0), (name, key)


def main():
    study = json.loads((BASE / "studies.json").read_text(encoding="utf-8"))["NHIS"]
    rows, drops, pairs = score(study)
    for name, items in (("programs.csv", rows), ("omit_one.csv", drops), ("pair_detail.csv", pairs)):
        verify_csv(name, items)
    reference = np.asarray(study["ref"])[:, :15]
    laws = {k: np.mean(v["law"], axis=0) for k, v in study["programs"].items()}
    delta = 0.0
    for row in rows:
        result = fit(laws[row["program"]], laws["1S"], reference)
        assert result["rank_min"] == row["rank"]
        assert result["tied_including_identity"] == row["ties"]
        delta = max(delta, abs(row["original"] - result["identity_mae_pp"]),
                    abs(row["all_mean"] - result["mean_720_mae_pp"]))
    assert delta < 1e-8
    authors = [row for row in rows if row["role"] in "PCXYZ"]
    assert len(rows) == 42 and len(authors) == 30
    assert sum(r["gain"] > 0 for r in authors) == 30
    assert sum(r["rank"] <= 10 for r in authors) == 23
    assert sum(r["original"] < r["gaussian"] for r in authors) == 25
    print(f"42 programs checked by both solvers. Largest MAE difference {delta:.3g} pp.")
    subset = [r for r in pairs if r["program"][-1] in "PCXYZ"]
    most = max(set(r["pair"] for r in subset), key=lambda name: np.mean(
        [r["gaussian"] - r["original"] for r in subset if r["pair"] == name]))
    print("Original, reassigned mean and Gaussian MAE in percentage points")
    for title, data in (("All pairs", subset), ("Excluding " + most, [r for r in subset if r["pair"] != most])):
        print(title, *(f"{np.mean([r[k] for r in data]):.6f}" for k in ("original","all_mean","gaussian")))


if __name__ == "__main__":
    main()
