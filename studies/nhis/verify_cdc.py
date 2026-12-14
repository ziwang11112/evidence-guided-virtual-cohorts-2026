"""Optional verification using separately obtained CDC files. Nothing is downloaded or written."""

import argparse
import json
import hashlib
from pathlib import Path
import zipfile

import numpy as np
import pandas as pd

from endpoints import binary, check, names, LEVELS, metrics

R = Path(__file__).resolve().parent / "data"


def raw(y, folder):
    assert y in (2022, 2023)
    path = folder / f"{y}.zip"
    assert (
        hashlib.sha256(path.read_bytes()).hexdigest()
        == json.loads((R / "files.json").read_bytes())[path.name]["sha256"]
    )
    cols = [f for f in names if f != "CURRENT_ASTHMA"] + ["ASEV_A", "ASTILL_A", "HHX"]
    with zipfile.ZipFile(path) as z:
        with z.open(f"adult{y % 100}.csv") as fh:
            d = pd.read_csv(fh, usecols=cols, dtype={"HHX": str})
    assert d.HHX.notna().all() and d.HHX.is_unique
    keep = (
        d.AGEP_A.between(18, 85)
        & d.SEX_A.isin([1, 2])
        & d.PHSTAT_A.isin(LEVELS["PHSTAT_A"])
        & d.BMICAT_A.isin(LEVELS["BMICAT_A"])
    )
    for c in binary:
        if c != "CURRENT_ASTHMA":
            keep &= d[c].isin([1, 2])
    keep &= d.ASEV_A.eq(2) | (d.ASEV_A.eq(1) & d.ASTILL_A.isin([1, 2]))
    return d, keep


def cohort(y, folder):
    d, keep = raw(y, folder)

    z = d[keep].copy()
    z["CURRENT_ASTHMA"] = np.where(z.ASEV_A.eq(2), 2, z.ASTILL_A)
    for c in binary:
        z[c] = z[c].eq(1).astype(int)
    z = z[names].astype(int)
    check(z)
    return z


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path, help="Local folder containing 2022.zip and 2023.zip")
    args = parser.parse_args()
    earlier = cohort(2022, args.folder)
    later = cohort(2023, args.folder)
    assert (len(earlier), len(later)) == (26014, 27525)
    estimates = metrics(later)
    reference = json.loads((R / "measured.json").read_bytes())
    for k, value in reference.items():
        np.testing.assert_allclose(estimates[k], value, rtol=0, atol=1e-9)
    print(f"Matched {len(reference)} NHIS summary statistics.")
