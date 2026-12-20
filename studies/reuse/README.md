# Choosing and reusing programs in 2024

[Complete simulations, their manifest and row verification](../../synthetic/reuse/README.md) are available separately from the aggregate analysis below.

Can the same program estimate how often two conditions co-occur and how many people report several conditions? The 2024 studies ask both questions with six binary responses in three age groups per survey.

## Replay

With Python 3.12 and NumPy installed, run from the package root

```sh
python -B studies/reuse/replay.py
```

The script reconstructs sample estimates from model probabilities and seeds, checks every recorded estimate and decision label, and calculates the losses again using exact probabilities. It verifies all panels against [stats.json](stats.json), then writes the new results to `outputs/reuse.json`. The whole-package command `python -B reproduce.py --figures` also draws the comparison. No survey records or provider calls are needed.

## Choosing from existing programs

Each of six sets contains a one-factor model with equal loadings, a multifactor model and a pairwise log-linear model. Some programs appear in several sets. For each set the agent chose a model for each task in three cyclic label orders. A swap applies each choice to the other task. Each row below averages the three orders within each set before averaging the six sets.

| 2024 survey | Choices changed | Chosen MAE | Swapped MAE | Uniform MAE | Multifactor MAE | Wins / ties / losses vs swap |
|---|---:|---:|---:|---:|---:|---:|
| BRFSS | 11/18 | 0.468 | 0.657 | 0.647 | 0.449 | 6 / 0 / 0 |
| NSCH | 7/18 | 0.677 | 0.708 | 0.919 | 0.682 | 4 / 1 / 1 |

Errors are percentage points. Both surveys met the planned criterion of lower average error with at least four wins against the swapped choices. The multifactor policy was competitive in both.

## Writing programs for NHIS

Each of six sets had seven new programs. The experiment tested four practical policies on the same 2024 reference. The first three rows below use models chosen before selection. The fourth uses three candidates with unrestricted designs.

| Policy | Programs for pairs and counts | Combined MAE (pp) | Job seconds | Estimated USD |
|---|---|---:|---:|---:|
| `direct` | Separate programs P and C | 0.376 | 153.3 | 0.0655 |
| `reuse_first` | Designated model X for both | 0.355 | 79.4 | 0.0338 |
| `rule` | Assigned multifactor M and single-factor S | 0.330 | 103.2 | 0.0464 |
| `matched` | Choose separately among X, Y and Z | 0.385 | 280.3 | 0.1236 |

Selection beat separate designs in two of six sets, missing the primary criterion of lower average error with at least four wins. Reusing X won three and lost three. The mean job time fell by 48.2% and estimated charges by 48.4% for these two planned uses. These six comparisons share a reference. They cannot establish equivalent accuracy or savings for an unforeseen analysis.

## Inputs and units

- [studies.json](studies.json) contains historical summaries (`inputs`, ending with the rate of any positive response), 2024 single-item rates (`singles`), weighted reference rates (`ref`), model probabilities (`law`), synthetic estimates (`rates`), menus and choices. Every law has 64 binary patterns in lexicographic order. A program has three seeds, each covering three age groups. Each systematic draw uses 30,000 observations per group. Temporary pattern indices stay in memory.
- [requests.json](requests.json) includes the NHIS 2024 design prompts and the selection prompts for all three surveys. The replay checks task identifiers and decodes the recorded labels. It does not rerun the agent, infer how a program was fitted or reproduce the original survey weights.
- The first 15 estimate columns are the pairs in lexicographic field-index order, followed by rates for at least two and at least three positives. We average the three draws before taking absolute errors. Pair MAE averages 45 rates. Count MAE averages six rates. Combined MAE is the mean of these two losses. Output vectors give pair, count, combined, at least two and at least three MAE. The `oracle` row uses the reference after scoring and serves only as a hindsight benchmark.
- [jobs.json](jobs.json) stores measured job seconds, estimated charges in US dollars and call counts for 42 NHIS design jobs and 36 selection jobs. One repair brings the total to 79 calls. The first seven cached latencies count once. For `matched`, we add the three design jobs and the mean of one pair and one count decision over the three orders. The `selection` row is the average of a single decision. The full ledger includes the extra order checks and totals an estimated USD 1.57. The code uses unrounded values throughout.
- Durations start with prepared evidence and cover model calls, execution, draws and analysis where applicable. Summing job times excludes manual preparation and review. The ledger has no job start timestamps, so it cannot reconstruct elapsed time across parallel workers. Charges are archived estimates.

## NHIS 2024 assignment analysis


Run python -B placement.py --out replayed to recompute programs.csv, pair_detail.csv and omit_one.csv. Inputs are the same studies.json probabilities and reference estimates as in the reuse replay. A second implementation, independent_ipf.py, verifies the assignments with proportional fitting. It writes independent_ipf.csv. The primary diagnostic scores the mean model probability distribution. The seed-first sensitivity averages pair estimates after fitting. Exact probabilities can give slightly different numbers than simulated tables. Ranks include the identity. A rank of 1 with 720 ties for the Gaussian control means every assignment has the same predictions.

The unrestricted group includes P, C, X, Y and Z in all six panels. The study team specified the families for M and S. All comparisons with the reference are retrospective. The supplied CSVs keep every comparison. Run python -B check_placement.py from this directory for the two-solver verification. From the package root use python -B figures/plot_placement.py to draw Figure 19.

## The cardiac example in Figure 13

From this directory run python -B cardiac.py with NumPy and pandas. It reconstructs the outputs of the 1X program from the last line of request X in requests.json. The model sees the list of fields, age groups, last year's single rates and rate of any report, and current single rates. The survey comparison and all other model results enter after generation. The solver also verifies all 720 percentages in panel B using a second implementation. Panel C contains exact model estimates averaged before scoring. Figure 16 uses three sampled tables per program for the policy comparison. The two approaches can differ slightly.

The first panel's reusable program, 1X, is a logistic-normal mixture. General loadings connect all six items, metabolic loadings connect the first three, and cardiac loadings connect coronary heart disease, heart attack and stroke. Links in Figure 13A indicate nonzero loadings. They have no causal interpretation. The illustration was selected after reading the first programs, before the survey's joint estimates were available. The 720 assignments and omission check were retrospective.
