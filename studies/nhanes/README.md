# NHANES • 60 survey fields from aggregate evidence

[Complete synthetic tables and field guide](../../synthetic/nhanes/README.md). The 54 final tables are available for direct analysis. The verification script scores the unaltered files, including implausible values.

If a study invites adults who meet at least three of four criteria for follow-up, how much does it matter which measurements belong to the same person? Each program has its own comparison. We keep its four marker rates within each age and sex group, vary which markers occur together and repeat the analysis.

## Run the comparison

From this directory, use Python 3.10+ with NumPy.

```sh
python -B replay.py
python -B check_scoring.py
```

The replay verifies the 36 original requests and responses, aligns 108 draw summaries by program and seed, and checks the primary results against [the measured summaries](data/measured.csv). No network, model account, individual records or execution of model-generated code is required. The second command checks the formulas on invented records.

| Analysis | Independent | Keep BMI and HDL paired | Also keep pressure and HbA1c paired | Agent's joint model | Programs closer than independence |
| --- | ---: | ---: | ---: | ---: | ---: |
| At least three criteria, percentage points | 5.98 | 4.46 | 4.23 | **2.29** | 18/18 |
| At least two criteria, percentage points | **2.61** | — | — | 4.56 | 0/18 |
| 24 standardized regression slopes | 0.079 | — | — | **0.041** | 18/18 |

Entries are mean absolute errors. Lower values indicate closer agreement with the later sample. For each program we average over three random seeds **before** taking absolute errors. We then weight the six age and sex groups or 24 coefficients equally and average over programs. For the two-pair comparison the two pairs vary independently.

The same 18 programs show an apparent reversal when the threshold changes. The broader group includes both exactly two and at least three criteria. Under independence their signed errors had opposite signs in 105 of 108 program–group comparisons. In 62 comparisons the joint model brought both components closer while moving their sum farther away. The six measured groups recur across programs.

## Follow one decision

The [evidence](prompts/evidence.txt) gives means and standard deviations by group. The [design request](prompts/S.txt) leaves the joint distribution open. In [VS12](programs/VS12.txt#L174-L191) the agent linked BMI and HDL through a shared factor with loadings 0.93 and −0.40. Neither source specified these values. The [worked example](TRACE.md) connects these choices to the measurements. The pooled screening estimates in Figure 4 differ from the mean absolute errors above because pooled percentages weight people equally.

## Study design and files

- [Eligibility and evidence](SOURCES.md) and [protocol](PLAN.md). The earlier survey contributed 4,208 complete cases summarized by the investigators. Two articles overlap this earlier cycle. The later sample contains 4,172 adults. Both cycles had been used for other analyses. These are unweighted sample comparisons.
- [Prompt files](prompts/). The same GPT-6.1 Sol configuration used six sessions per request. The request was [direct](prompts/R.txt), [design and checks](prompts/S.txt) or [design with named use](prompts/T.txt). The shared [system instruction](prompts/system.txt) applied to both stages. The second prompt included the draft, its [execution report](prompts/feedback.json) and a revision request. `replay.py` reconstructs the user messages and verifies canonical JSON string hashes. Responses are verified as UTF-8 text with LF line endings. The feedback preserves the original stdout truncation at 4,000 characters.
- [Agent programs](programs/) are untrusted plain text for inspection. In `VS12`, V marks this study, S the request, 1 the session (0–5) and 2 the final version (1 for a draft). The agent could retain its draft. Only final versions enter the main results.
- [Draw summaries](data/draw_estimates.csv) include group rates (`n` intact, `p` independent), marker frequencies (`one`) and slopes (`b` intact, `c` independent). [Partial pairing summaries](data/block_draws.csv) use `bridge` for one pair and `blocks` for two. M and F with the lower age limit identify each group. [Reference resamples](data/boot.csv) contain aggregate rates from 2,000 stratified resamples. The middle 95% of primary error reductions spans 2.38 to 4.62 percentage points.
- [Scoring code](scoring.py) shows how to obtain the main estimates from an aligned, complete, recoded table. The replay recomputes independent marker rates from marginal frequencies. It uses archived estimates for paired rates and regression coefficients because the margins alone cannot reconstruct them. It does not rerun model calls or reconstruct the private input tables.
