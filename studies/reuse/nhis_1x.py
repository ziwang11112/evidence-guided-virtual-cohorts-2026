# Family: Logistic-normal latent factor mixture
import numpy as np
import pandas as pd


def generate(observed, spec, seed):
    # Inputs are the supplied weighted single prevalences and the 2023 union.
    # Only the dependence structure is transferred between survey years.
    # Intercepts are recalibrated to each year's marginal prevalences.
    #
    # A shared factor represents general morbidity; a metabolic factor links
    # hypertension, cholesterol and diabetes. An ischemic factor links coronary
    # disease and heart attack, with a weaker loading for stroke. These factors
    # describe correlated reports, not logical implications between diagnoses.
    #
    # The union identifies one overall dependence scale per age, but does not
    # identify the joint distribution. Equal mixing over two ischemic-factor
    # strengths regularizes this uncertainty without adding observed evidence.
    previous = np.asarray(
        spec["previous_2023_single_then_any_pct"], dtype=float
    ) / 100.0
    target = np.asarray(spec["target_2024_single_pct"], dtype=float) / 100.0

    def normal_rule(n):
        x, w = np.polynomial.hermite.hermgauss(n)
        return np.sqrt(2.0) * x, w / np.sqrt(np.pi)

    z, wz = normal_rule(19)
    u, wu = normal_rule(9)
    v, wv = normal_rule(23)
    zz, uu, vv = np.meshgrid(z, u, v, indexing="ij")
    latent = np.column_stack((zz.ravel(), uu.ravel(), vv.ravel()))
    weights = (
        wz[:, None, None] * wu[None, :, None] * wv[None, None, :]
    ).ravel()
    weights /= weights.sum()

    patterns = (
        (np.arange(64)[:, None] >> np.arange(5, -1, -1)) & 1
    ).astype(bool)

    general_loadings = np.array([1.0, 0.95, 1.12, 1.05, 1.0, 1.05])
    metabolic_loadings = np.array([0.45, 0.45, 0.50, 0.0, 0.0, 0.0])

    def logistic(x):
        return 1.0 / (1.0 + np.exp(-np.clip(x, -45.0, 45.0)))

    def conditional_probabilities(margins, scale, ischemic_strength):
        ischemic_loadings = np.array(
            [0.0, 0.0, 0.0, ischemic_strength, 0.25, ischemic_strength]
        )
        loadings = np.vstack(
            (scale * general_loadings, metabolic_loadings, ischemic_loadings)
        )
        offsets = latent @ loadings
        variance = np.sum(loadings * loadings, axis=0)
        intercepts = (
            np.log(margins / (1.0 - margins))
            * np.sqrt(1.0 + 0.35 * variance)
        )

        # Newton calibration uses the same quadrature as the final joint law.
        for _ in range(24):
            probabilities = logistic(offsets + intercepts)
            fitted = np.sum(weights[:, None] * probabilities, axis=0)
            error = fitted - margins
            if np.max(np.abs(error)) < 2e-11:
                break
            derivative = np.sum(
                weights[:, None] * probabilities * (1.0 - probabilities),
                axis=0,
            )
            intercepts -= np.clip(
                error / np.maximum(derivative, 1e-12), -2.0, 2.0
            )
        return logistic(offsets + intercepts)

    def union_probability(margins, scale, strength):
        probabilities = conditional_probabilities(margins, scale, strength)
        return 1.0 - np.sum(
            weights * np.prod(1.0 - probabilities, axis=1)
        )

    def fit_scale(margins, union, strength):
        # Larger shared heterogeneity generally reduces the union at fixed
        # marginals. A bounded fit avoids extrapolating to nearly nested reports.
        low, high = 0.0, 5.0
        if union_probability(margins, low, strength) <= union:
            return low
        if union_probability(margins, high, strength) >= union:
            return high
        for _ in range(25):
            middle = 0.5 * (low + high)
            if union_probability(margins, middle, strength) > union:
                low = middle
            else:
                high = middle
        return 0.5 * (low + high)

    masses = []
    for age_index in range(3):
        age_mass = np.zeros(64)
        for strength in (1.9, 2.7):
            scale = fit_scale(
                previous[age_index, :6], previous[age_index, 6], strength
            )
            probabilities = conditional_probabilities(
                target[age_index], scale, strength
            )
            component = np.empty(64)
            for pattern_index, pattern in enumerate(patterns):
                conditional_mass = np.prod(
                    np.where(pattern[None, :], probabilities,
                             1.0 - probabilities),
                    axis=1,
                )
                component[pattern_index] = np.sum(
                    weights * conditional_mass
                )
            age_mass += 0.5 * component / component.sum()

        # Positive support permits the host's exact marginal IPF adjustment.
        age_mass = np.maximum(age_mass, 1e-15)
        masses.extend(age_mass / age_mass.sum())

    return pd.DataFrame(
        {"row_id": np.arange(192, dtype=int),
         "mass": np.asarray(masses, dtype=float)}
    )