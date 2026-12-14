"""Rates are sample percentages. Product controls condition on sex and age stratum."""

import numpy as np

D = ["HYPEV_A", "CHDEV_A", "STREV_A", "DIBEV_A", "CANEV_A", "ARTHEV_A", "COPDEV_A", "CURRENT_ASTHMA"]
COST = ["MEDDL12M_A", "MEDNG12M_A"]
names = (
    ["AGEP_A", "SEX_A"]
    + D
    + COST
    + ["HOSPONGT_A", "SMKEV_A", "NOTCOV_A", "CHLEV_A", "ANXEV_A", "DEPEV_A", "PHSTAT_A", "BMICAT_A"]
)
assert len(names) == len(set(names)) == 20
binary = names[2:18]
LEVELS = {k: [0, 1] for k in binary} | {"SEX_A": [1, 2], "PHSTAT_A": [1, 2, 3, 4, 5], "BMICAT_A": [1, 2, 3, 4]}
cells = [s + str(age) for s in ("M", "F") for age in (18, 45, 65)]


def groups(d):
    return np.where(d.SEX_A.eq(1), 0, 3) + np.searchsorted([45, 65], d.AGEP_A, side="right")


def check(z):
    assert z.columns.tolist() == names
    assert z.AGEP_A.between(18, 85).all() and (z.AGEP_A % 1 == 0).all()
    assert all(z[c].isin(v).all() for c, v in LEVELS.items())
    assert set(groups(z)) == set(range(6))


def metrics(d):
    check(d)
    g = groups(d)
    output = {}
    for i, key in enumerate(cells):
        cell = d.loc[g == i]
        illnesses = cell[D].to_numpy(dtype=float)
        count = illnesses.sum(axis=1)
        cost = cell[COST].eq(1).any(axis=1).to_numpy()
        stay = cell.HOSPONGT_A.to_numpy(dtype=float)
        prob = np.ones(1)
        for q in illnesses.mean(axis=0):
            prob = np.convolve(prob, [1 - q, q])
        multi = count >= 2
        if not np.any(multi):
            raise ValueError("empty chronic group")
        values = dict(
            A=multi.mean(),
            B=cost[multi].mean(),
            C=(count >= 3).mean(),
            D=stay[multi].mean(),
            iA=prob[2:].sum(),
            iB=cost.mean(),
            iC=prob[3:].sum(),
            iD=stay.mean(),
        )
        output[key + "_N"] = int(len(cell))
        output.update({key + "_" + k: float(100 * v) for k, v in values.items()})
    assert all(np.isfinite(v) for v in output.values())
    return output
