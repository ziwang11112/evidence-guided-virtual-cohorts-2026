"""NHANES screening and regression estimands on a recoded, complete panel.

Only NumPy is required. Private rows are never loaded by the aggregate replay.
This readable implementation follows the original field order and definitions.
"""

from collections.abc import Mapping

import numpy as np

GROUPS = ("M20", "M40", "M60", "F20", "F40", "F60")
PREDICTORS = ("BMXBMI", "SMQ020", "PAQ650")
OUTCOMES = ("LBDHDD", "LBXGH", "SBP", "LBXSUA", "LBXSCR", "LBXHGB", "LBXWBCSI", "LBXSGTSI")
MARKERS = ("adiposity", "pressure", "glycemia", "lipids")


def independent_count(rates):
    """PMF of a sum of independent Bernoulli indicators given their rates."""
    mass = np.array([1.0])
    for p in rates:
        if not 0 <= p <= 1:
            raise ValueError("Expected a probability in [0, 1]")
        mass = np.convolve(mass, [1 - p, p])
    return mass


def screen(flags):
    """Report the observed and reassigned rates for one stratum in percent."""
    f = np.asarray(flags, dtype=float)
    if f.ndim != 2 or f.shape[1] != 4 or not len(f) or not np.isin(f, [0, 1]).all():
        raise ValueError("Expected one or more rows of four binary markers")
    rates = f.mean(axis=0)
    product = independent_count(rates)
    counts = f.sum(axis=1)
    result = {f"one_{k}": 100 * p for k, p in zip(MARKERS, rates)}
    for k in (2, 3):
        result[f"n{k}"] = 100 * (counts >= k).mean()
        result[f"p{k}"] = 100 * product[k:].sum()

    # Split the four flags into BMI + HDL and pressure + HbA1c.
    def pmf(i, j):
        return np.bincount((f[:, i] + f[:, j]).astype(int), minlength=3) / len(f)

    first = pmf(0, 3)
    result["bridge"] = 100 * np.convolve(first, independent_count(rates[1:3]))[3:].sum()
    result["blocks"] = 100 * np.convolve(first, pmf(1, 2))[3:].sum()
    return result


def analyze(columns: Mapping):
    """Return the main screening and slope fields for a mapping of arrays.

    Use the variables in SOURCES.md after coding, eligibility and complete-case
    selection. This function computes the estimates, not eligibility or QC.
    """
    fields = ("RIDAGEYR", "RIAGENDR") + PREDICTORS + OUTCOMES
    panel = np.column_stack([columns[name] for name in fields]).astype(float)
    age, sex, bmi, smoking, recreation, hdl, a1c, sbp = panel[:, :8].T
    dbp = np.asarray(columns["DBP"], dtype=float)
    if dbp.shape != age.shape or not np.isfinite(panel).all() or not np.isfinite(dbp).all():
        raise ValueError("Columns must be complete, finite and aligned")
    if np.any((age < 20) | (age > 79) | (age % 1 != 0)) or not np.isin(sex, [1, 2]).all():
        raise ValueError("Check age and sex codes")
    if not np.isin([smoking, recreation], [0, 1]).all():
        raise ValueError("Recode smoking and recreation to 0 or 1")
    flags = np.column_stack((
        bmi >= 30, (sbp >= 130) | (dbp >= 85), a1c >= 5.7, hdl < np.where(sex == 1, 40, 50),
    ))
    centered = panel - panel.mean(axis=0)
    intact = centered.T @ centered
    product = np.zeros_like(intact)
    result = {}
    for group in GROUPS:
        lo = int(group[1:])
        keep = (sex == (1 if group[0] == "M" else 2)) & (age >= lo) & (age < lo + 20)
        if not keep.any():
            raise ValueError(f"Missing group {group}")
        result[f"{group}_size"] = int(keep.sum())
        result.update({f"{group}_{k}": v for k, v in screen(flags[keep]).items()})
        mean = centered[keep].mean(axis=0)
        product += keep.sum() * np.outer(mean, mean)
    for metric in ("n2", "p2", "n3", "p3"):
        result[f"ALL_{metric}"] = sum(
            result[f"{g}_size"] * result[f"{g}_{metric}"] for g in GROUPS
        ) / len(age)

    # Within strata the product distribution preserves each variance but
    # removes cross-covariances. Between-stratum differences are unchanged.
    np.fill_diagonal(product, intact.diagonal())
    scales = np.sqrt(intact.diagonal())
    if (scales <= 0).any():
        raise ValueError("Constant field in the regression panel")
    for label, matrix in (("b", intact), ("c", product)):
        slopes = np.linalg.solve(matrix[:5, :5], matrix[:5, 5:])
        standardized = slopes * scales[:5, None] / scales[5:]
        for i, x in enumerate(PREDICTORS, start=2):
            for j, y in enumerate(OUTCOMES):
                result[f"{label}_{y}_{x}"] = standardized[i, j]
    return result
