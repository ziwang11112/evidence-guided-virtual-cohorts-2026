# Figure guide

## Figures in the manuscript

| Figure | Analysis | Material |
|---|---|---|
| [1 · From evidence to a model](../docs/figures/framework.png) | HINTS illustration with and without medical descriptions | [Counts](../studies/factorial/hints_figure1_counts.csv) and [survey estimates](../studies/factorial/EXAMPLE.csv) |
| [2 · Four surveys](../docs/figures/effects.png) | Effects of descriptions and model family | [Program scores](../studies/factorial/scores.csv) |
| [3 · Medical descriptions](../docs/figures/mechanism.png) | Label assignment, fitted interactions and fixed counts | [Panel guide and data](../studies/mechanism/README.md) |
| [6 · Specific pairs](../docs/figures/pairing.png) | Pair errors and the comparison at fixed counts | [Pair errors](../studies/factorial/pair_errors.csv) and [scoring](../studies/factorial/reproduce.py) |
| [4 · Screening panels A–D](../docs/figures/screening.png) | Two thresholds in NHANES | [Worked example](../examples/README.md) and [replay](../studies/nhanes/README.md) |

## Rebuild twelve portable plots

From the package root run `python -B reproduce.py --figures`. The command checks the released inputs and reruns the aggregate analyses before rendering PDF and PNG copies in `outputs/`. The portable plots use DejaVu Sans. The paper uses Biolinum. The portable examples for Figures 1 and 4 have different layouts and some different panels. The images above are rendered from the manuscript artwork.

| Output stem | Renderer | What to read |
|---|---|---|
| decision | [plots.py](../studies/factorial/plots.py) | Companion plot for Figure 1. Compare the agent's two designs in HINTS. |
| effects | [plots.py](../studies/factorial/plots.py) | Figure 2. Compare pairs and thresholds across four surveys. |
| mechanism | [plot.py](../studies/mechanism/plot.py) | Figure 3. Trace descriptions and fitted pair associations. |
| allocation | [plots.py](../studies/factorial/plots.py) | Figure 6. Show individual pairs and preserve counts. |
| cardiac | [plot_cardiac.py](plot_cardiac.py) | Figure 13. Follow program 1X through its factors, the 720 assignments and the sensitivity of 30 programs to one pair. |
| placement | [plot_placement.py](plot_placement.py) | Figure 19. Compare all pairs under reassignment and the Gaussian model. |
| `clustering` | [plot.py](plot.py) | Companion plot for Figure 4. Follow the change in threshold and the signed errors. |
| `reuse` | [plot_reuse.py](plot_reuse.py) | Compare task errors, combined error over six sets and summed job durations for the two planned NHIS 2024 analyses. |
| `associations` | [plot.py](plot.py) | Compare synthetic coefficients with measured diamonds. The BMI axis uses a different scale. |
| `agent_design` | [plot_agent_design.py](plot_agent_design.py) | Compare screening and regression winners in draft 3. The tests check the choices against the archived draws. |
| `selection` | [plot_selection.py](plot_selection.py) | Compare NHANES selections, hindsight choices and always retuning. |
| `nhis` | [plot_nhis.py](plot_nhis.py) | Explore how the two 2023 cost items can each have the right rate yet occur together too rarely. |

The `reuse` renderer reads `outputs/reuse.json` from the [2024 replay](../studies/reuse/). The `nhis` plot reads the [earlier NHIS study](../studies/nhis/data/). The two cardiac plots use [NHIS probabilities and scores](../studies/reuse/). The other renderers use [archived plot inputs](inputs/). For numerical reproduction from probabilities or draw summaries, see [the replication guide](../docs/replication.md).
