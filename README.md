# Scientific Agents as Generative Model Designers for Biomedical Data Synthesis

[Synthetic data](synthetic/README.md) · [Key results](key_results.py) · [Four surveys](studies/factorial/README.md) · [60-field example](examples/README.md) · [Paper to code](docs/replication.md) · [Figure guide](figures/README.md)

**How many people have both high blood pressure and diabetes?** A study may report how common each condition is without saying how often they occur together. We ask a scientific agent to choose which variables to link, specify the strength of those links and write a sampling program. We then apply the same medical analysis to synthetic and observed records.

![The agent turns study summaries into a joint model. With medical descriptions it groups blood pressure, glucose and heart history under a shared factor.](docs/figures/framework.png)

*Figure 1 · The same numbers, two models.* In this HINTS example, both programs received 39 percentages. For adults aged 45–64, the estimated share reporting both high blood pressure and diabetes or high blood sugar rose from **11.45%** with item IDs to **13.62%** with medical descriptions. The weighted survey estimate was **15.00%**. Inspect the [ID program](studies/factorial/masked.txt), [description program](studies/factorial/named.txt) and [counts behind the figure](studies/factorial/hints_figure1_counts.csv).

## Download and check the simulations

The [data guide](synthetic/README.md) links **1,425 compressed CSV files**, field dictionaries and offline checks. Of these, 558 tables cover the three primary experiments from 186 programs. The remaining 867 files document additional studies, including the 60-field model comparisons and the four medical applications. The [inventory](synthetic/inventory.csv) also lists failed body composition outputs for inspection. Download the entire snapshot to run all checks. [Sources and use conditions](synthetic/USE.md) describe the survey inputs and release boundaries.

## Reproduce the main results

From the repository root, run this command with Python 3.12. It reads aggregate files using only the standard library. No patient records, API keys or network access are needed.

```sh
python -B key_results.py
```

| Analysis | Comparison | Mean absolute error |
|---|---|---:|
| HINTS · prevalence of pairs | Item IDs → medical descriptions | 0.910 → **0.614** pp |
| NHANES · at least three of four findings | Independent → joint sampling | 5.98 → **2.29** pp |
| NHANES · at least two of four findings | Independent → joint sampling | **2.61** → 4.56 pp |
| NHANES · 24 standardized coefficients | Independent → joint model | 0.079 → **0.041** |

Lower error means closer agreement with survey estimates. **pp** denotes percentage points. The two studies test different questions.

## Which conditions occur together?

Across **96 programs** in four US surveys, we varied access to medical descriptions independently of the freedom to choose a model family. All four surveys showed lower average error for pairs with descriptions. HINTS was reserved for evaluation of the joint estimates. There, medical descriptions reduced mean absolute error by **32.5%**.

![All four surveys have lower pair error with the correct description assignment.](docs/figures/mechanism.png)

*Figure 3 · Medical descriptions and co-occurrence.* We held the numerical inputs fixed and reassigned descriptions to other items. The agent then produced less accurate pair estimates in each survey. Panels B and C examine how assigning interactions to particular pairs affects the result. See the [panel guide](studies/mechanism/README.md), [216 simulated tables](synthetic/labels/) and [individual pairs in the main experiment](docs/figures/pairing.png).

[Four-survey contrasts (Figure 2)](docs/figures/effects.png) · [Design and scoring](studies/factorial/README.md) · [Scores for all 96 programs](studies/factorial/scores.csv)

## What changes when the screening rule changes?

For NHANES, 18 programs each generated three tables of 4,172 adults with 60 fields, giving **225,288 synthetic records**. We compared the agent's joint models with independence at the same synthetic risk frequencies within each age and sex group. All 18 programs were closer to the survey for the stricter rule. All 18 were farther away for the broader rule.

![NHANES screening. Modeling dependence improves estimates at three findings. At two, the starting frequencies can reverse the comparison.](docs/figures/screening.png)

*Figure 4 · Screening results.* Thin lines in panel B show individual programs. Panel D shows how an underestimate of the starting rate can offset a correctly predicted decrease in eligibility.

Follow the worked example from [study summaries](studies/nhanes/prompts/evidence.txt) to the [agent's program](examples/vs12.py), [analysis code](studies/nhanes/scoring.py) and [results](examples/README.md). The example generates synthetic records in memory and checks each draw against archived statistics.

## Run the full package

Use a fresh Python 3.12 environment. The first command installs the dependencies. The remaining commands run offline.

```sh
python -m pip install -r requirements.txt
python -B -m unittest discover -s tests -v
python -B reproduce.py --all
```

| To inspect | Run from the repository root |
|---|---|
| Table 2, effects of descriptions and model family, and sensitivity to omitting a pair | `python -B studies/factorial/reproduce.py` |
| The complete 60-field sampling example | `python -B examples/screening.py` |
| Screening and adjusted regressions across all 18 programs | `python -B studies/nhanes/replay.py` |
| Reusable cardiac model with 64 response patterns per age group | `python -B studies/reuse/cardiac.py` |

The [replication guide](docs/replication.md) maps the analyses to their inputs, including the [model adaptation](studies/adaptation/README.md), [NHIS](studies/nhis/README.md) and [program reuse](studies/reuse/README.md) studies. The full command verifies file hashes and writes replay outputs and portable plots to `outputs/`.

**Scope.** The full replay rebuilds the four-survey draws and reanalyzes all released NHANES simulations. The worked examples run archived sampling code locally. No model calls are needed. Source survey records, private logs and credentials stay outside the package. Results describe groups and cannot establish an individual's medical history.
