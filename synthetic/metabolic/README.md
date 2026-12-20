# Indonesia · pairs of metabolic abnormalities

These are complete simulated tables for the final programs in one application. The 18 programs each generated 25,432 rows for each of three seeds (131521, 131523, 131527). The 54 tables contain 1,373,328 synthetic rows. Each is a separate simulation. Pooling them as independent study participants would overstate the sample size.

The agent saw the article text and published tables. The request specified the sample size, field definitions and units. Each program sampled a full table from scratch, with no source participant records, observed covariates or lookup keys. A separate analysis used the article's companion data after the simulations were frozen. This release includes only six aggregate reference rates from that analysis. The same published study supplied the generation evidence and evaluation population.

## Read the files

- [fields.csv](fields.csv) defines all 12 simulated variables and the position column. The synthetic row number restarts at zero in every table and carries no link to a survey participant.
- [manifest.csv](manifest.csv) lists the policy, program, seed, size and SHA-256 digest of each compressed file and its original CSV. Each gzip file in [tables](tables/) expands to the original frozen CSV byte for byte, including its row order.
- Program IDs use R for a direct table request, S for a request with model design instructions and T for the same instructions plus the intended pair analysis. Each policy has six programs. The final digit 2 indicates the delivery after a preview. Drafts and preview draws are excluded.
- [draw_rates.csv](draw_rates.csv) contains the six overall joint percentages from the original analysis of each draw. [reference.csv](reference.csv) contains their unweighted study reference percentages.

## Reproduce the primary analysis

With Python 3.10+ and NumPy installed, run `python verify.py` in this directory. This reads only the public files, verifies both digests for every table, validates the schema, recomputes all 324 joint percentages and checks the frozen comparison.

The four flags are waist circumference at least 90 cm for men or 80 cm for women, triglycerides at least 150 mg/dL, HDL below 40 mg/dL for men or 50 mg/dL for women and fasting plasma glucose at least 100 mg/dL. A pair counts when both flags occur in the same row, regardless of the other two. The comparison multiplies the two single-flag frequencies within each synthetic table. For each method, average the three seeds first, take the absolute difference from the corresponding reference percentage, then average equally across 18 programs and six pairs. Mean absolute error was **2.257 percentage points** using simulated pairs and **2.778** using products of marginal frequencies.

The reference analysis used 23,530 adults with complete age, sex, residence and all four measurements. It omitted medication rules and survey weights. The flags describe measured abnormalities in that subset. They do not give a clinical diagnosis or a national estimate. This is a secondary analysis of the source study. Individual simulated measurements may be implausible. For example, 42 rows have HDL above total cholesterol. The files preserve all such rows for audit. Use them for methods research only.

## Source and attribution

Cahyaningsih I, Rokhman MR, Sudikno, Postma MJ, van der Schans J (2025). [Accuracy of the Modified Finnish Diabetes Risk Score (Modified FINDRISC) for detecting metabolic syndrome: Findings from the Indonesian national health survey](https://doi.org/10.1371/journal.pone.0314824). PLOS ONE 20(2), e0314824. © 2025 Cahyaningsih et al. [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). [PLOS licensing policy](https://journals.plos.org/plosone/s/licenses-and-copyright).

The synthetic variables adapt the paper's definitions and published summaries. The six aggregate reference rates are new calculations using the study's [S1 data](https://doi.org/10.1371/journal.pone.0314824.s001). Neither the original article nor its participant files are distributed here. The original authors have not endorsed these simulations.
