# Scientific Agents as Generative Model Designers for Biomedical Data Synthesis

[Worked example](examples/README.md) · [Paper to code](docs/replication.md) · [NHANES](studies/nhanes/) · [Model adaptation](studies/adaptation/) · [NHIS](studies/nhis/)

A survey can tell us how many adults have high blood pressure and how many have low HDL without telling us how often they are the **same people**. Can an agent decide how to pair the measurements well enough to estimate who meets a screening rule?

This repository lets you inspect those decisions, generate a 60-field synthetic table and check the medical analyses against a later survey. **No patient files, model credentials or network access are needed after installation.**

![Three model designs with the same evidence. A retuned factor model has the lowest screening error. Rank swaps have the lowest regression error.](docs/agent-design.png)

*Figure 2. One draft, three candidate programs. The agent chose the retuned model under both priorities. The example was selected after scoring. The [selection replay](studies/adaptation/) covers all 12 drafts, including the failed proposal.*

## Quick start

From the repository root, in a fresh Python 3.12 environment, run

```sh
python -m pip install -r requirements.txt
python -B examples/screening.py
python -B reproduce.py --all
```

The example runs one reviewed sampling program three times, keeping the synthetic rows in memory. It checks 118 statistics per draw against the archived outputs. The full command also verifies file hashes, recalculates the three main experiments and renders five result figures in `outputs/`. To replay the aggregate comparisons alone, install NumPy and run `python -B reproduce.py`.

## What changes when the same values are paired differently?

The control starts with **each program's own generated values** within age and sex groups. It removes the relationship being tested and keeps the reference sample fixed. Lower mean absolute error is better. Read across a row, since the endpoints have different units.

| Analysis | Matched control | Joint model | Programs with lower error |
|---|---:|---:|---:|
| NHANES · at least three of four screening criteria | 5.98 pp | **2.29 pp** | 18/18 |
| NHANES · at least two of the same criteria | **2.61 pp** | 4.56 pp | 0/18 |
| NHANES · 24 standardized regression coefficients | 0.079 | **0.041** | 18/18 |
| NHIS · two or more chronic conditions | 2.95 pp | **0.89 pp** | 12/12 |
| NHIS · cost barrier among adults with multiple conditions | **1.48 pp** | 2.42 pp | 3/12 |

*pp = percentage points. Each program contributes one comparison per row after averaging three draws. The NHIS cost control keeps the two cost responses together. Measured estimates describe unweighted complete cases.*

Changing the screening threshold reversed the result even though the tables stayed the same. Under independent assignment, errors for exactly two and at least three criteria often canceled. [Reproduce the decomposition](studies/nhanes/replay.py).

## Which decisions did the agent make?

1. **Write a sampler.** Compare the [summary evidence](studies/nhanes/prompts/evidence.txt) with the [actual program](examples/vs12.py). The agent chose the distribution families, latent structure and strengths of the links.
2. **Edit a draft.** Keeping evidence and questions fixed, prioritizing regression over equal priority lowered regression error in 10 of 12 drafts.
3. **Choose among programs.** When the priority switched between screening and regression, the agent kept its selection in 21 of 24 comparisons. [Inspect the decisions](studies/adaptation/data/choices.csv).

These comparisons test particular modeled relationships and decisions. They do not rank the agent against a human statistician. The paper uses independent sessions of one model in the main experiments.

## Repository guide

| Directory | Start here |
|---|---|
| [examples](examples/) | In-memory generation and analysis of the program in Figure 1 |
| [studies/nhanes](studies/nhanes/) | Evidence, prompts, 36 source listings, draw summaries and matched controls |
| [studies/adaptation](studies/adaptation/) | Edit and selection comparisons, priority prompts and sensitivity checks |
| [studies/nhis](studies/nhis/) | Independent survey task, cost overlap analysis and optional local CDC verification |
| [figures](figures/) | Plotting code and aggregate inputs for Figures 2–5 and 10 |
| [tests](tests/) | Independent small examples and cross-checks against the figures |

The [replication guide](docs/replication.md) explains which results are regenerated from a program and which start from archived statistics. The release excludes patient records, generated rows, provider logs and third-party publications. Synthetic records illustrate analysis assumptions. They cannot establish an individual's medical history or guide care.
