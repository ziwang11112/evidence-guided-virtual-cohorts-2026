# Four-arm survey analysis

[Complete synthetic tables and field guide](../../synthetic/README.md). The main survey experiment includes 288 complete draws. See the separate label experiment for the follow-up.

Run the following command from this directory with Python 3.8 or later.

```sh
python reproduce.py
```

The script reads the three adjacent CSV files, checks the design and prints the analysis. It uses only the Python standard library. The files can be moved together, and the script can also be invoked by path from any directory. It writes no results to disk.

## Design

BRFSS 2023, NSCH 2023 and NHIS 2024 form the development set. The development mean weights these surveys equally. HINTS 2024 is a separate evaluation. Each survey has six blocks with one program per arm. Within a block, the programs receive the same numerical inputs and item order.

| Arm | Item information | Allowed family |
| --- | --- | --- |
| A | Descriptions | Open |
| B | IDs | Open |
| C | Descriptions | Pairwise log-linear |
| D | IDs | Pairwise log-linear |

The agent sets the parameters in every arm. The open arms can also choose a pairwise family.

## Inputs

All numerical scores are mean absolute errors (MAEs) in percentage points. The script starts from scored aggregates. It does not generate programs, estimate survey rates, simulate records or refit the distributions.

* `scores.csv` contains 96 program scores keyed by `study`, `block` (1 through 6) and `arm`. The sampled errors use estimates averaged over three simulations before taking absolute deviations from weighted survey estimates. The `pair` outcome averages 15 inclusive pairs across three age bands. The `two` and `three` outcomes each average three age bands for at least two and at least three positive items. Their mean is `count`.
* The same file contains `exact_pair` and `exact_count`, calculated directly from program probabilities. For `count_matched_pair`, the maximum-entropy comparison preserves each program's six item marginals and the distribution of the total number of positive items from zero to six in each age band. Each comparison uses its own program's count distribution.
* `pair_errors.csv` contains 15 rows per survey. Each arm column gives the sampled MAE for that pair, averaged over three age bands and six programs. `Gaussian` is available only for HINTS. The script checks that each column's mean agrees with the corresponding overall pair MAE within 1e-10 percentage points.
* `hints_gaussian.csv` gives the sampled and exact MAEs of the HINTS single-factor Gaussian comparator. This comparator uses the same numerical inputs as the agents. It fits one latent correlation per age band to the historical percentage reporting any positive item and applies it with the current marginals.

## Reading the output

For each block, `Labels` equals `((B - A) + (D - C)) / 2`, `Choice` equals `((C - A) + (D - B)) / 2` and `Inter` equals `(B - A) - (D - C)` on errors. Positive main effects indicate lower error with descriptions or open family choice. A positive interaction indicates a larger description benefit with open choice. `L+` and `C+` count blocks with positive effects out of six per survey or 18 across development. The script requires the complete 24-block archive.

The second table repeats the description contrast using the original and count-matched exact pair errors. The last two columns compare each program with its own projection, averaged within descriptions (A and C) or IDs (B and D). A positive value means the original program had lower pair error. HINTS gives a description contrast of +0.295418 before projection and +0.004344 after projection.

The HINTS relative reduction divides the sampled description contrast by the mean of B and D. `Gaussian-A` subtracts A's error from the Gaussian error. For each HINTS primary contrast, the script drops one entire pair at a time and averages the remaining 14 pair contrasts. The reporting rule requires at least five complete blocks, a sampled reduction of at least 0.05 percentage points, a positive exact reduction and positive reductions under all 15 omissions. The margin is a reporting convention without a clinical interpretation.

The block counts describe variation among programs on the same surveys. Current marginals and joint survey references use the same respondents. The comparisons measure agreement with those references, and do not quantify clinical utility or performance in new populations.


## Figure sources

The two text files are the submitted source for the first numbered HINTS block, provided for inspection only. The item order was mental health, blood pressure, lung, cancer, glucose and heart history. [EXAMPLE.csv](EXAMPLE.csv) contains estimates for the worked example. [hints_figure1_counts.csv](hints_figure1_counts.csv) gives the counts pooled across three synthetic draws per program for ages 45–64. The [manuscript diagram](../../docs/figures/framework.png) includes a general workflow and this worked comparison. The two programs were chosen for illustration before the study team opened the joint survey outcomes. The previously dispatched quartet was block 6.

Run `python -B plots.py` inside this folder to draw the example, four survey effects and pair allocation plots. The plot script needs NumPy and Matplotlib. The manuscript version uses the Biolinum font through figure_style.py where available. A standalone copy defaults to DejaVu Sans. Plots read the aggregate files and do not execute the text files.
