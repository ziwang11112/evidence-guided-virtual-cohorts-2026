# From evidence to a screening estimate

Run `python -B examples/screening.py` from the repository root. This example uses the original program **VS12**, selected for its explicit factor loadings before reference scoring. A fresh model call is unnecessary.

| Pooled statistic | Within-group independence | Original pairing | Measured sample |
|---|---:|---:|---:|
| At least three screening criteria | 13.67% | 17.49% | 19.49% |
| At least two screening criteria | 44.10% | 43.32% | 45.85% |
| Standardized BMI coefficient for HDL | ≈ 0 | −0.314 | −0.301 |

The first two rows weight adults equally. The main error comparison in the paper weights six groups equally across all programs. Individual rates and group-averaged absolute errors answer different questions.

## Read the design

1. Inspect the [request](../studies/nhanes/prompts/S.txt) and [evidence](../studies/nhanes/prompts/evidence.txt). Earlier survey summaries specify univariate means and standard deviations or category counts. Published studies have different populations and adjustments.
2. Open [vs12.py](vs12.py). Search for `factors`, `loads` and `shifts`. The agent used 11 latent factors. A shared adiposity factor enters the BMI score with loading 0.93 and the HDL score with loading −0.40. Their product, −0.372, describes the model's score correlation before transformation. The adjusted BMI coefficient in the table is a different quantity.
3. [screening.py](screening.py) generates 4,172 synthetic adults per seed. It passes the sample size and target description to the program. Only after generation does the script read the reference summaries for comparison.
4. [scoring.py](../studies/nhanes/scoring.py) applies the same screening and regression definitions to the intact and matched distributions. The blood pressure criterion combines systolic and diastolic status before any reassignment.

The 60 medical and demographic fields exclude the synthetic row index. The source code matches the archived [program text](../studies/nhanes/programs/VS12.txt) apart from trailing whitespace. The script reads that program as a normal, reviewed module. It never executes other model responses or user-supplied strings. The model's comments and bounds document its own assumptions.
