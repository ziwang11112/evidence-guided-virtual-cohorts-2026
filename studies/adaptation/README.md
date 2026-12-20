# When does the requested analysis change the model?

[Complete simulations, their manifest and row verification](../../synthetic/adaptation/README.md) are available separately from the aggregate analysis below.

These experiments start from the **same 12 initial programs** for a 60-field NHANES table. One experiment asks the agent to edit each program. The other asks it to choose among finished candidates. The two experiments differ in several design details, so compare priorities **within** each experiment.

Run from this directory with Python and NumPy. The replay reads aggregate results, makes no model calls and writes no files.

```sh
python replay.py
```

## Reading the results

| Decision | Comparison | Risk clustering MAE (pp) | Regression MAE |
|---|---|---:|---:|
| Edit a draft, rewrites allowed | Equal priority to analysis-specific priority | 2.092 → 2.072 | 0.04971 → 0.04172 |
| Choose a program | Uniform choice to analysis-specific choice | 2.673 → 2.307 | 0.06013 → 0.05588 |
| Choose a program | Always retune to analysis-specific choice | 2.243 → 2.307 | 0.05165 → 0.05588 |

Lower mean absolute error (MAE) is better. Regression priority improved 10 of 12 drafts when rewrites were allowed. The agent changed parameters and retained the scoring function in all 36 such edits. At selection time, switching between clustering and regression priorities left **21 of 24** choices unchanged.

For the worked example in the model design figure, see draft 3 in [the candidate inventory](data/candidates.csv). Retuning gave the lowest clustering error (1.86 percentage points). Swapping ranks gave the lowest regression error (0.0401 standardized units). Both orders elicited the retuned program for both analyses. The example was chosen after scoring.

## Study design

- GPT-6.1 Sol sessions received six age-by-sex group summaries from NHANES 2013–14 (4,208 adults) and published statistics. The initial sessions did not see the analyses. Later sessions saw both questions but no answers from the 2015–16 comparison sample (4,172 adults). Both survey cycles had appeared in prior project work.
- **A** prioritizes the percentage meeting at least three of four criteria. Each group contributes equally. The four flags are BMI ≥30, systolic pressure ≥130 or diastolic pressure ≥85, HbA1c ≥5.7%, and HDL below 40 mg/dL for men or 50 mg/dL for women. **B** prioritizes 24 standardized coefficients from eight regressions with BMI, smoking, vigorous recreation, age, sex and an intercept. **G** gives equal priority to both analyses.
- **Editing** pairs each priority with either parameter edits only (P) or permission to rewrite the scoring function (F). This gives 72 edited programs. Within each draft and seed, the host fixes each field's values by group. The agent assigns scores that determine how those values are paired.
- **Selection** uses a retuned program (R) and two requested alternatives (X, Y) per draft. The parser rejected draft 6's X proposal for duplicate parameter names. The 35 eligible programs formed 11 sets of three and one set of two. A separate agent saw code and preview diagnostics under anonymous labels K, L and M. Each priority had two display orders. Choices were locked before evaluation.

## Recalculation and limits

[replay.py](replay.py) averages three seed estimates for each endpoint, takes absolute differences from [the reference](data/reference.csv) and averages over six groups or 24 coefficients. Uniform choice averages candidate errors within each set. The focused strategy averages errors from its two selections. Gains subtract the second error from the first. Pointwise intervals use 20,000 paired resamples of the 12 drafts with the measured reference fixed. The script also drops each seed in turn to check how often the two analyses have different hindsight winners.

[Editing](data/editing.csv) and [selection](data/selection.csv) contain one vector of estimates per program and seed. Group names give sex and the lower age limit of a 20-year band. Coefficients use `b_outcome_predictor` in NHANES field codes. [Choices](data/choices.csv) records candidate order, the anonymous label and its decoded program. [Prompt templates](prompts.json) retain the study instructions with placeholders for the evidence, program code, briefs and previews. The templates are for inspection.

Fixing height, weight and BMI separately during editing produced BMI discrepancies above 0.5 kg/m² in 40.25% of generated rows. A post hoc check recomputed BMI from height and weight in both datasets. The replay averages the resulting **program-level** regression errors in [the edit audit](data/edit_audit.csv) (0.04922 → 0.04145). Selection instead derived weight from BMI and height. These files reproduce the comparisons from aggregate inputs. Rebuilding individual tables and fitting the regressions from rows are outside this replay.
