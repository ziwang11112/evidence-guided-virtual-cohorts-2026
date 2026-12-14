import json
import numpy as np
import pandas as pd


def generate(observed, spec, seed):
    # Evidence A: supplied 2013-14 NHANES complete-case summary, field rows and
    # six sex/age columns M20/M40/M60/F20/F40/F60. Includes eligible pregnancies.
    # Transporting its unweighted stratum composition and marginal distributions
    # to 2015-16 is an assumption: no next-cycle estimates were supplied.
    # Eligibility is represented by generating complete records aged 20-79;
    # missingness, survey weights, pregnancy status and SEQN are not generated.
    #
    # Decision after the execution report: retain the model. Execution succeeded;
    # marginal discrepancies are plausible finite-sample variation. Evidence B
    # has different eligibility and cycles, so its discrepancies are not a reason
    # to force calibration. Neither rounding noise nor an analysis result is fit.
    #
    # Joint dependence, distribution families and feasibility bounds are modeling
    # assumptions, not identified by A. Conditional on sex/20-year band, latent
    # factors link adiposity, activity, metabolism, vascular/renal function,
    # inflammation, hematology and liver chemistry. Residual age variation within
    # bands is independent; fine-age and race/education associations are unknown.
    #
    # Evidence B: Frontiers in Nutrition 2022, doi:10.3389/fnut.2022.899780,
    # Methods/Table 1, ages 20-60, 2005-14. Raw-count percentages below are
    # diagnostic comparisons, not targets. Flegal JAMA 2016, Table 3, reports
    # weighted adjusted obesity ORs excluding pregnancy. Its smoking contrasts
    # cannot be applied to SMQ020 (current and former combined); none are imposed.
    rng = np.random.default_rng(seed)
    n = int(spec["n"])
    site = spec["site"]
    columns = """RIDAGEYR RIAGENDR RIDRETH3 DMDEDUC2 SMQ020
PAQ605 PAQ620 PAQ635 PAQ650 PAQ665 MCQ010 MCQ160A MCQ160N MCQ160B
MCQ160C MCQ160D MCQ160E MCQ160F MCQ160G MCQ160M MCQ160K MCQ160L
MCQ160O MCQ220 BPQ020 DIQ010 BMXBMI BMXWAIST BMXHT BMXWT BMXARMC
SBP DBP BPXPLS LBXTC LBDHDD LBXGH LBXWBCSI LBXRBCSI LBXHGB
LBXMCVSI LBXRDW LBXPLTSI LBXMPSI LBXSAL LBXSAPSI LBXSASSI
LBXSATSI LBXSBU LBXSCA LBXSCR LBXSGL LBXSGTSI LBXSIR LBXSKSI
LBXSNASI LBXSPH LBXSTB LBXSTR LBXSUA""".split()

    sizes = np.array([772, 735, 543, 808, 809, 541])
    raw = n * sizes / sizes.sum()
    counts = np.floor(raw).astype(int)
    counts[np.argsort(-(raw - counts))[:n - counts.sum()]] += 1
    group = np.repeat(np.arange(6), counts)
    rng.shuffle(group)
    out = {c: np.zeros(n, dtype=float) for c in columns}
    out["RIAGENDR"] = 1 + (group >= 3).astype(int)

    # A: race codes 1/2/3/4/6/7 and education codes 1/2/3/4/5.
    race = np.array([
        [13.6, 8.16, 43.13, 19.17, 11.01, 4.92],
        [14.42, 8.71, 40.95, 19.59, 13.74, 2.59],
        [13.63, 8.84, 42.17, 24.31, 9.39, 1.66],
        [14.11, 10.02, 38.86, 19.8, 12.38, 4.83],
        [14.34, 10.75, 40.54, 18.67, 12.61, 3.09],
        [11.65, 11.28, 45.29, 20.7, 9.98, 1.11]])
    edu = np.array([
        [3.11, 14.12, 26.3, 31.22, 25.26],
        [8.03, 13.61, 21.9, 27.07, 29.39],
        [12.34, 13.81, 23.76, 25.05, 25.05],
        [3.09, 12.5, 18.07, 40.1, 26.24],
        [7.29, 12.48, 20.4, 31.52, 28.31],
        [12.75, 12.75, 23.11, 31.24, 20.15]])
    # A: percent yes; output codes are 1=yes, 0=no, borderline diabetes=0.
    binary_text = """
SMQ020 45.6 48.44 61.88 30.57 37.82 39.56
PAQ605 31.99 28.84 19.71 14.73 11.62 7.21
PAQ620 44.3 35.78 31.68 38.24 28.18 24.4
PAQ635 32.64 28.3 22.84 26.73 22.5 18.3
PAQ650 45.21 24.9 10.13 27.6 18.91 10.35
PAQ665 43.65 42.31 41.44 43.56 45.86 41.4
MCQ010 16.19 10.07 10.13 18.69 16.81 17.38
MCQ160A 5.31 17.28 38.49 6.68 28.68 55.82
MCQ160N 1.55 5.17 10.87 0 1.73 3.33
MCQ160B .26 1.5 5.71 .12 2.6 4.44
MCQ160C .13 3.27 9.94 .62 1.24 5.91
MCQ160D .52 1.36 5.34 .25 1.61 3.33
MCQ160E .52 3.13 10.5 .5 1.85 4.62
MCQ160F .26 1.9 5.34 .37 1.61 6.1
MCQ160G .13 .68 2.76 .25 1.48 2.77
MCQ160M 1.81 2.59 6.08 7.3 15.82 22
MCQ160K 2.85 2.45 3.68 3.84 8.65 8.13
MCQ160L 1.68 4.35 5.16 1.24 5.44 5.55
MCQ160O .26 2.86 6.63 .37 3.58 3.88
MCQ220 .91 4.49 18.42 3.71 7.79 18.3
BPQ020 14.38 32.79 57.83 12.87 33.37 62.11
DIQ010 1.04 12.65 25.97 2.1 11.74 21.26
"""
    binary = {r.split()[0]: np.array(r.split()[1:], float)
              for r in binary_text.strip().splitlines()}

    # A: mean,sample SD in original field units:
    # BMI kg/m2; waist/height/arm cm; weight kg; pressures mm Hg; pulse /min.
    # TC/HDL/BUN/calcium/creatinine/glucose/phosphorus/bilirubin/TG/urate mg/dL;
    # GH/RDW %; WBC/platelets 1000/uL; RBC million/uL; HGB/albumin g/dL;
    # MCV/MPV fL; ALP IU/L; AST/ALT/GGT U/L; iron ug/dL; K/Na mmol/L.
    # Glucose and triglycerides are nonfasting-unrestricted serum measurements.
    continuous_text = """
BMXBMI 27.91,6.191 28.71,5.679 28.676,5.609 28.545,7.774 29.998,7.824 29.544,6.53
BMXWAIST 96.059,15.936 101.419,14.804 104.549,14.965 94.062,17.658 98.612,17.361 99.823,14.166
BMXHT 175.965,7.565 174.928,7.84 172.777,7.563 162.148,6.885 161.358,6.821 158.478,6.815
BMXWT 86.648,21.103 88.181,20.086 85.925,19.305 75.269,22.011 78.264,21.752 74.306,17.311
BMXARMC 34.303,4.717 34.475,4.403 33.169,4.271 31.867,5.753 32.748,5.583 32.229,5.135
SBP 118.414,11.162 123.362,14.771 131.926,17.597 110.705,10.903 119.937,15.734 131.903,19.169
DBP 68.528,12.038 74.655,11.092 69.224,13.26 66.808,10.476 71.558,10.355 67.152,14.155
BPXPLS 72.003,11.129 71.48,11.829 68.615,11.083 76.79,11.511 73.424,11.117 71.275,11.524
LBXTC 181.65,38.397 196.08,40.339 180.256,42.654 178.851,36.619 199.386,40.49 198.985,39.774
LBDHDD 46.464,12.578 48.287,14.967 48.389,14.563 55.309,15.269 57.855,16.399 59.645,16.618
LBXGH 5.285,.448 5.88,1.249 6.108,1.132 5.279,.653 5.799,1.243 6.074,1.19
LBXWBCSI 7.369,2.089 7.141,2.233 7.122,2.037 7.839,2.434 7.292,2.297 6.957,2.058
LBXRBCSI 5.048,.377 4.904,.451 4.732,.491 4.46,.382 4.474,.395 4.432,.417
LBXHGB 15.242,1.054 14.924,1.271 14.491,1.386 13.15,1.177 13.233,1.331 13.307,1.16
LBXMCVSI 88.692,4.695 89.626,5.589 90.639,5.35 87.874,6.213 88.41,6.944 89.642,6.052
LBXRDW 13.283,.711 13.504,.982 13.83,1.006 13.68,1.494 13.934,1.635 13.902,1.116
LBXPLTSI 227.324,53.982 221.86,54.48 208.628,53.79 257.709,59.664 252.146,61.154 239.17,59.523
LBXMPSI 8.483,.944 8.433,.945 8.443,.903 8.488,.944 8.537,.944 8.464,.942
LBXSAL 4.507,.281 4.324,.299 4.233,.31 4.181,.35 4.159,.314 4.168,.298
LBXSAPSI 63.671,19.125 65.967,21.641 66.573,24.405 61.74,36.109 68.183,28.808 72.366,25.459
LBXSASSI 28.465,34.187 27.903,18.627 25.67,10.476 22.332,15.417 24.289,16.441 24.643,10.259
LBXSATSI 31.623,24.251 31.268,28.291 24.188,10.372 20.931,17.534 22.571,16.774 21.359,11.905
LBXSBU 12.31,3.893 13.747,5.766 16.223,7.605 10.067,3.241 11.899,4.766 14.832,5.601
LBXSCA 9.562,.322 9.441,.338 9.464,.364 9.369,.375 9.411,.38 9.523,.375
LBXSCR .961,.186 1.022,.656 1.142,.635 .713,.135 .764,.314 .848,.357
LBXSGL 92.161,19.024 111.638,50.075 114.287,43.893 91.428,20.32 105.377,50.174 112.904,46.52
LBXSGTSI 28.593,35.651 36.388,48.84 28.02,25.507 20.646,35.303 29.124,63.234 27.227,34.014
LBXSIR 93.934,35.671 91.852,37.52 88.737,33.482 79.375,39.591 75.292,35.594 77.497,28.356
LBXSKSI 4.001,.312 4.056,.329 4.156,.397 3.915,.303 3.956,.335 4.032,.384
LBXSNASI 139.955,2.035 139.604,2.234 140.07,2.214 139.163,1.922 139.698,2.354 140.043,2.433
LBXSPH 3.833,.591 3.718,.585 3.612,.559 3.879,.581 3.893,.562 3.957,.526
LBXSTB .742,.372 .711,.375 .706,.321 .557,.252 .559,.245 .592,.251
LBXSTR 160.372,162.369 179.407,135.114 160.646,109.774 119.593,85.082 138.88,86.092 155.222,108.323
LBXSUA 6.055,1.209 5.921,1.317 6.064,1.317 4.54,1.07 4.774,1.171 5.182,1.377
"""
    cont = {}
    for line in continuous_text.strip().splitlines():
        t = line.split()
        cont[t[0]] = np.array([
            list(map(float, p.split(","))) for p in t[1:]])

    age_m = [29.273, 49.301, 67.54, 29.66, 48.922, 67.434]
    age_s = [5.703, 5.712, 5.391, 5.867, 5.72, 5.264]
    # Maximum-entropy discrete age distributions matching A's two moments.
    # Treat sample SD as the transported population SD (uncertainty unavailable).
    for g in range(6):
        ix = np.flatnonzero(group == g)
        k = len(ix)
        if not k:
            continue
        ages = np.arange(20 + 20 * (g % 3), 40 + 20 * (g % 3))
        x = (ages - age_m[g]) / age_s[g]
        f = np.column_stack((x, x * x))
        theta = np.zeros(2)
        target = np.array([0., 1.])
        for _ in range(30):
            lp = f @ theta
            p = np.exp(lp - lp.max())
            p /= p.sum()
            fm = p @ f
            centered = f - fm
            cov = centered.T @ (p[:, None] * centered)
            step = np.linalg.solve(cov + 1e-10 * np.eye(2), target - fm)
            theta += np.clip(step, -1, 1)
        lp = f @ theta
        p = np.exp(lp - lp.max())
        p /= p.sum()
        out["RIDAGEYR"][ix] = rng.choice(ages, k, p=p)
        out["RIDRETH3"][ix] = rng.choice(
            [1, 2, 3, 4, 6, 7], k, p=race[g] / race[g].sum())
        out["DMDEDUC2"][ix] = rng.choice(
            np.arange(1, 6), k, p=edu[g] / edu[g].sum())

    # Standard normal factors: adiposity, glycemia, activity, vascular, renal,
    # inflammation, red-cell mass, cell size, liver, lipids, smoking propensity.
    factors = rng.normal(size=(n, 11))

    def score(weights):
        z = np.zeros(n)
        ss = 0.
        for j, w in weights.items():
            z += w * factors[:, j]
            ss += w * w
        return z + np.sqrt(max(0., 1 - ss)) * rng.normal(size=n)

    loads = {
        "BMXBMI": {0: .93}, "BMXWAIST": {0: .87}, "BMXHT": {},
        "BMXARMC": {0: .85}, "SBP": {0: .25, 3: .65, 4: .15},
        "DBP": {0: .23, 3: .55}, "BPXPLS": {2: -.28, 5: .2},
        "LBXTC": {9: .65}, "LBDHDD": {0: -.4, 2: .18, 9: .2},
        "LBXGH": {1: .85, 0: .2}, "LBXSGL": {1: .85, 0: .2},
        "LBXWBCSI": {5: .65, 10: .2}, "LBXRBCSI": {6: .84, 7: -.2},
        "LBXHGB": {6: .85, 7: .23}, "LBXMCVSI": {7: .85},
        "LBXRDW": {5: .3, 6: -.3, 7: -.3}, "LBXPLTSI": {5: .3},
        "LBXMPSI": {5: -.15}, "LBXSAL": {5: -.25},
        "LBXSAPSI": {8: .35}, "LBXSASSI": {8: .8},
        "LBXSATSI": {8: .8, 0: .2}, "LBXSBU": {4: .7},
        "LBXSCR": {4: .8, 6: .15}, "LBXSCA": {5: -.1},
        "LBXSGTSI": {8: .65, 0: .2}, "LBXSIR": {6: .25, 5: -.15},
        "LBXSKSI": {4: .25}, "LBXSNASI": {1: -.15},
        "LBXSPH": {4: .15}, "LBXSTB": {8: .2},
        "LBXSTR": {9: .55, 0: .35, 1: .25}, "LBXSUA": {4: .4, 0: .35}}
    normal = {
        "BMXHT", "SBP", "DBP", "BPXPLS", "LBXRBCSI", "LBXHGB",
        "LBXMCVSI", "LBXSAL", "LBXSCA", "LBXSKSI", "LBXSNASI", "LBXSPH"}
    shifts = {
        "BMXBMI": 12., "BMXWAIST": 40., "BMXARMC": 12.,
        "LBXGH": 3.8, "LBXSGL": 45., "LBXRDW": 9., "LBXSCR": .25}
    bounds = {
        "BMXHT": (125, 210), "BMXBMI": (13, 85), "BMXWAIST": (45, 200),
        "BMXARMC": (15, 65), "SBP": (75, 250), "DBP": (25, 145),
        "BPXPLS": (36, 150), "LBXRBCSI": (2, 7.5), "LBXHGB": (6, 21),
        "LBXMCVSI": (55, 125), "LBXSAL": (2, 5.8), "LBXSCA": (7, 12),
        "LBXSKSI": (2.6, 6.2), "LBXSNASI": (125, 153),
        "LBXSPH": (1.5, 6.5), "LBXGH": (3.8, 18), "LBXSGL": (45, 650)}

    # Gaussian or shifted lognormal marginals: parameters derive analytically
    # from A's mean/SD. Bounds and subsequent identities can alter moments.
    for c, params in cont.items():
        if c == "BMXWT":
            continue
        z = score(loads.get(c, {}))
        mu, sd = params[group, 0], params[group, 1]
        if c in normal:
            val = mu + sd * z
        else:
            shift = shifts.get(c, 0.)
            sigma = np.sqrt(np.log1p((sd / (mu - shift)) ** 2))
            val = shift + (mu - shift) * np.exp(sigma * z - .5 * sigma**2)
        if c in bounds:
            val = np.clip(val, *bounds[c])
        out[c] = val

    # Definitional BMI identity takes priority over matching weight moments.
    out["BMXWT"] = out["BMXBMI"] * (out["BMXHT"] / 100.)**2
    # Pulse pressure >=15 is a conservative assumed feasibility restriction.
    # BP is the mean of three even-mm-Hg readings, hence a 2/3-mm-Hg lattice.
    out["DBP"] = np.minimum(out["DBP"], out["SBP"] - 15.)
    out["SBP"] = np.round(out["SBP"] * 1.5) / 1.5
    out["DBP"] = np.round(out["DBP"] * 1.5) / 1.5
    out["BPXPLS"] = np.round(out["BPXPLS"] / 2) * 2
    # Total cholesterol must exceed HDL; 25 mg/dL residual is an assumption.
    out["LBXTC"] = np.maximum(out["LBXTC"], out["LBDHDD"] + 25.)

    # Rank thresholds fix rounded A stratum prevalences, a marginal calibration
    # choice rather than an assertion of known 2015-16 rates. Shared factors
    # induce comorbidity without defining diagnosis from a single lab result.
    for c, probs in binary.items():
        if c.startswith("PAQ"):
            w = {2: .65, 0: -.18}
        elif c == "SMQ020":
            w = {10: .7, 2: -.15}
        elif c == "DIQ010":
            w = {1: .8, 0: .25}
        elif c == "BPQ020":
            w = {3: .65, 0: .3, 4: .2}
        elif c in ("MCQ160B", "MCQ160C", "MCQ160D", "MCQ160E", "MCQ160F"):
            w = {3: .65, 1: .2, 10: .2, 4: .2}
        elif c in ("MCQ010", "MCQ160G", "MCQ160K", "MCQ160O"):
            w = {5: .4, 10: .5}
        elif c == "MCQ160N":
            w = {4: .4, 0: .35}
        elif c == "MCQ160L":
            w = {8: .65}
        elif c == "MCQ160A":
            w = {0: .35, 5: .2, 2: -.15}
        else:
            w = {5: .2}
        s = score(w)
        y = np.zeros(n, dtype=int)
        for g in range(6):
            ix = np.flatnonzero(group == g)
            take = int(round(len(ix) * probs[g] / 100.))
            if take:
                y[ix[np.argsort(s[ix])[-take:]]] = 1
        out[c] = y

    df = pd.DataFrame(out, columns=columns)
    integer = ["RIDAGEYR", "RIAGENDR", "RIDRETH3", "DMDEDUC2"] + list(binary)
    df[integer] = df[integer].astype(np.int64)
    df.insert(0, "row_id", np.arange(n, dtype=np.int64))
    df.attrs["site"] = site
    df.attrs["model_limitations"] = (
        "2013-14 unweighted complete-case marginals transported to 2015-16; "
        "dependence assumed; no measured next-cycle calibration or weights."
    )

    # Checks recomputed from returned records. A: source field means and BMI
    # sample SD, in kg/m2, mg/dL and %. B: percentages derived from raw counts.
    # No claim of identical eligibility or available sampling uncertainty.
    checks = {}
    for g, label in enumerate(["M20", "M40", "M60", "F20", "F40", "F60"]):
        mask = (
            (df.RIAGENDR == (1 if g < 3 else 2)) &
            (df.RIDAGEYR >= 20 + 20 * (g % 3)) &
            (df.RIDAGEYR < 40 + 20 * (g % 3)))
        if mask.sum():
            for c in ["BMXBMI", "LBDHDD", "LBXGH"]:
                checks["A_" + label + "_" + c + "_mean"] = [
                    float(cont[c][g, 0]), float(df.loc[mask, c].mean())]
            if mask.sum() > 1:
                checks["A_" + label + "_BMXBMI_SD"] = [
                    float(cont["BMXBMI"][g, 1]),
                    float(df.loc[mask, "BMXBMI"].std(ddof=1))]
    eligible = df.RIDAGEYR.between(20, 60)
    for low, label, female, total, obese in [
        (True, "HDL_le49", 2964, 8015, 3875),
        (False, "HDL_gt49", 5508, 8436, 2274)]:
        mask = eligible & ((df.LBDHDD <= 49) if low else (df.LBDHDD > 49))
        if mask.sum():
            checks["B_" + label + "_female_pct"] = [
                100. * female / total,
                float(100. * (df.loc[mask, "RIAGENDR"] == 2).mean())]
            checks["B_" + label + "_BMIge30_pct"] = [
                100. * obese / total,
                float(100. * (df.loc[mask, "BMXBMI"] >= 30).mean())]
    print("EVIDENCE=" + json.dumps(checks, separators=(",", ":"), allow_nan=False))
    return df
