"""Recreate the worked example in Figure 1 in memory, without a model API."""

import csv
from contextlib import redirect_stdout
from io import StringIO
import json
from pathlib import Path
import sys

import numpy as np
from vs12 import generate

STUDY = Path(__file__).resolve().parents[1] / "studies" / "nhanes"
sys.path.insert(0, str(STUDY))
from scoring import analyze  # noqa: E402

SEEDS = (133021, 133023, 133027)
SPEC = {"n": 4172, "site": "NHANES 2015–16, unweighted complete examinations"}


def rows(name):
    with (STUDY / "data" / name).open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def simulate(seed):
    # Only the reviewed, static program in this directory runs. Its spec contains
    # no outcomes, target statistics, evidence labels or reference records.
    log = StringIO()
    with redirect_stdout(log):
        table = generate(None, SPEC.copy(), seed)
    if table.shape != (SPEC["n"], 61) or not table.row_id.is_unique:
        raise ValueError("Expected 60 fields and one synthetic row index")
    checks = json.loads(log.getvalue().removeprefix("EVIDENCE="))
    if not np.isfinite(list(checks.values())).all():
        raise ValueError("Non-finite source check")
    return analyze(table), checks


def main():
    outputs = [simulate(seed) for seed in SEEDS]
    # Look up recorded summaries only after generation. Every input row below
    # is a run or a statistic. No participant records are read or saved.
    recorded = {}
    for name in ("draw_estimates.csv", "block_draws.csv"):
        for row in rows(name):
            if row["key"] == "VS12":
                recorded.setdefault(int(row["seed"]), {}).update(row)
    for seed, (estimates, checks) in zip(SEEDS, outputs, strict=True):
        np.testing.assert_allclose(
            list(estimates.values()),
            [float(recorded[seed][k]) for k in estimates],
            rtol=1e-8,
            atol=1e-8,
            err_msg=f"Seed {seed}",
        )
    ref = {r["feature"]: float(r["measured"]) for r in rows("measured.csv")}
    print(f"VS12 | {len(outputs)} draws x {SPEC['n']:,} records x 60 fields")
    print(f"Per draw: {len(checks)} source checks, {len(estimates)} reproduced statistics")
    print("Pooled rates in percent. Slopes in standardized units.")
    print(f"{'Analysis':<32} {'Independent':>12} {'Joint':>9} {'Measured':>10}")
    for label, control, joint in [
        ("At least three criteria", "ALL_p3", "ALL_n3"),
        ("At least two criteria", "ALL_p2", "ALL_n2"),
        ("BMI coefficient for HDL", "c_LBDHDD_BMXBMI", "b_LBDHDD_BMXBMI"),
    ]:
        values = [np.mean([d[k] for d, _ in outputs]) for k in (control, joint)]
        print(f"{label:<32} {values[0]:>12.3f} {values[1]:>9.3f} {ref[joint]:>10.3f}")


if __name__ == "__main__":
    main()
