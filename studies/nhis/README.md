# Multiple conditions and access to care

[Complete simulations, their manifest and row verification](../../synthetic/access/README.md) are available separately from the aggregate analysis below.

Run `python -B studies/nhis/replay.py` from the repository root. NumPy is the only dependency for this replay.

We gave the agent [2022 summaries and published evidence](data/evidence.txt) and the 2023 target size. The 2022 sample contained 26,014 complete interviews and the 2023 reference contained 27,525. Age, sex and categorical coding are documented in [schema.json](data/schema.json). [Prompt templates](prompts.json) show the draft, edit, priority and choice instructions. The brace placeholder in BASE denotes the evidence text.

The host scaled the six group sizes and categorical counts by largest remainders. The agent wrote an age sampler and a function assigning scores to pair values. Three editors saw the same draft and preview. G gives both questions equal weight, A prioritizes the number of conditions and B prioritizes cost barriers. Twelve drafts yielded 36 submissions, of which 14 were distinct by program hash. The 108 draws comprised 42 distinct tables. Use the **12 draft blocks** as the comparison units.

| Endpoint | Analysis | What the matched control removes |
|---|---|---|
| A | At least two of eight chronic conditions | Dependence among the eight indicators |
| B | Either cost barrier among adults meeting A | Dependence between meeting A and the intact cost pair |
| C | At least three conditions | Dependence among the eight indicators |
| D | Overnight admission among adults meeting A | Dependence between meeting A and admission |

A and B were requested. C and D test reuse. The survey-year comparisons describe complete interviews within six age and sex groups. They use no population weights.

## What is recomputed?

[score.py](score.py) takes [draw summaries](data/draws.csv), [selection decisions](data/choices.csv) and [measured estimates](data/measured.json). It averages three draws before computing errors and evaluates 44 paired contrasts with 20,000 bootstrap resamples. [replay.py](replay.py) verifies the 36 program rows, 144 cell summaries, contrasts and the NHIS 2023 figure values. The prefix `i` denotes a matched control. `s` denotes selections averaged over two candidate orders. U is the expected error under uniform selection.

The [exploratory decomposition](data/access_decomposition.csv) explains the **signed** gap for cost barriers. The prevalence of either barrier equals the sum of the two rates minus their overlap. Models that underestimate overlap can overestimate the rate of either barrier even if both marginal rates are close. The subgroup's signed gap of +2.23 percentage points differs from its mean absolute error of 2.42.

## Optional check against public survey files

[files.json](data/files.json) lists original National Center for Health Statistics URLs and file digests. To check the reference separately, obtain the adult CSV archives under their applicable terms, store them outside the repository as `2022.zip` and `2023.zip` and run

```sh
python -B studies/nhis/verify_cdc.py /path/to/local/folder
```

This optional command uses pandas, checks the two archive hashes and complete-case counts, and recomputes all 54 stored 2023 reference fields using [endpoints.py](endpoints.py). Nothing is uploaded or written. These public files are unnecessary for the aggregate replay.
