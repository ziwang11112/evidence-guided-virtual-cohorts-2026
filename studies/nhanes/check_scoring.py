"""Check score formulas on invented records and enumerated combinations."""

from itertools import product

import numpy as np

from scoring import OUTCOMES, PREDICTORS, analyze, screen


def check_pairing():
    flags = np.array([[1, 1, 0, 1], [0, 1, 0, 0], [0, 1, 1, 0], [1, 0, 1, 0]])
    results = screen(flags)
    # Draw indices independently for each block and enumerate every possible tuple.
    cases = {
        "p3": [[0], [1], [2], [3]],
        "bridge": [[0, 3], [1], [2]],
        "blocks": [[0, 3], [1, 2]],
        "n3": [[0, 1, 2, 3]],
    }
    for key, blocks in cases.items():
        outcomes = []
        for ids in product(range(len(flags)), repeat=len(blocks)):
            count = sum(flags[i, cols].sum() for i, cols in zip(ids, blocks))
            outcomes.append(count >= 3)
        np.testing.assert_allclose(results[key], 100 * np.mean(outcomes))


def check_regression():
    rng = np.random.default_rng(917)
    size = 108
    data = {field: rng.normal(size=size) for field in OUTCOMES}
    data.update(
        RIDAGEYR=np.tile([29, 41, 66, 30, 56, 79], 18),
        RIAGENDR=np.tile([1, 1, 1, 2, 2, 2], 18),
        BMXBMI=rng.normal(27, 5, size),
        SMQ020=rng.integers(2, size=size),
        PAQ650=rng.integers(2, size=size),
        DBP=rng.normal(85, 12, size),
    )
    result = analyze(data)
    panel = np.column_stack([data[k] for k in ("RIDAGEYR", "RIAGENDR") + PREDICTORS + OUTCOMES])
    panel = (panel - panel.mean(axis=0)) / panel.std(axis=0)
    # A direct least-squares fit on standardized columns tests the intact estimates.
    slopes = np.linalg.lstsq(panel[:, :5], panel[:, 5:], rcond=None)[0]
    # For the product distribution subtract the within-group cross-products
    # outside the diagonal from the full cross-product matrix.
    adjusted = panel.T @ panel
    for group in range(6):
        values = panel[group::6]
        residuals = values - values.mean(axis=0)
        covariance = residuals.T @ residuals
        np.fill_diagonal(covariance, 0)
        adjusted -= covariance
    controls = np.linalg.solve(adjusted[:5, :5], adjusted[:5, 5:])
    for label, values in (("b", slopes), ("c", controls)):
        for i, x in enumerate(PREDICTORS, start=2):
            for j, y in enumerate(OUTCOMES):
                np.testing.assert_allclose(result[f"{label}_{y}_{x}"], values[i, j], atol=1e-12)


if __name__ == "__main__":
    check_pairing()
    check_regression()
    print("Passed: four marker assignments and 48 standardized coefficients on artificial data.")
