# Rebuild the main result figures

From the repository root run `python -B reproduce.py --figures`. The plots use saved aggregate inputs and the same axes, colors and estimates as the paper. The portable version uses DejaVu Sans and slightly wider panels where necessary. The printed article uses Biolinum.

| Figure | Renderer | What to read |
|---|---|---|
| 2 | [plot_agent_design.py](plot_agent_design.py) | Compare the winners for screening and regression in draft 3. The test suite verifies the errors and choices against the archived draws. |
| 3 | [plot.py](plot.py) | Follow the threshold change in panel B, then add the signed errors in panel C. |
| 4 | [plot.py](plot.py) | Compare the synthetic coefficients with the measured diamonds. The BMI axis has a different scale. |
| 5 | [plot_nhis.py](plot_nhis.py) | The cost items can each have the right rate yet occur together too rarely. |
| 10 | [plot_selection.py](plot_selection.py) | Compare actual selections, hindsight choices and always retuning. |

The output directory contains PDF and PNG versions plus a JSON summary of the screening and regression comparisons. Only Figure 5 reads from the NHIS [study directory](../studies/nhis/data/). The other renderers read [plot inputs](inputs/) saved for the manuscript. For numerical reproduction from draw summaries, start with [the study scripts](../docs/replication.md).
