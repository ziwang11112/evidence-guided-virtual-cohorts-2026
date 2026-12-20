# Paper to code

[Complete synthetic tables and field guide](../synthetic/README.md). The full replay verifies all 1,425 compressed CSV files, reconstructs survey draws, and recomputes NHANES screening and regression statistics.

Run `python -B key_results.py` from the package root to check the main estimates using only the Python standard library. Each of the [four surveys](../studies/factorial/README.md) contributes six matched blocks. The [NHANES comparison](../studies/nhanes/README.md) averages three draws per program before computing absolute errors. The [paper figures](../figures/README.md) show the comparisons at their original scales.

## Pick a starting point

| Question | Evidence and unit of comparison | Command from the root |
|---|---|---|
| Can I reproduce Table 2 and the effects in Figures 2 and 3? | 96 programs, four surveys, 24 matched blocks | `python -B studies/factorial/reproduce.py` |
| Which choices differed in Figure 1? | The first numbered HINTS block, two archived programs and their overlap estimates | [View the files](../studies/factorial/) |
| Can I generate and analyze the example in Figure 4? | One reviewed sampling program, three fixed seeds | `python -B examples/screening.py` |
| What changes if I preserve only selected relationships? | NHANES, 18 final programs, six groups, screening and regression | `python -B studies/nhanes/replay.py` |
| Do model decisions change when the request changes? | NHANES, 12 paired drafts, editing and selection | `python -B studies/adaptation/replay.py` |
| Does modeling one relationship help another survey task? | NHIS 2023, 12 paired drafts | `python -B studies/nhis/replay.py` |
| Can a single program serve two known uses, and does selection improve accuracy? | BRFSS, NSCH and NHIS 2024, six sets per survey, with job accounting in NHIS | `python -B studies/reuse/replay.py` |
| Can I build the 1X cardiac model in Figure 13? | Original response, archived inputs, pair probabilities checked by two solvers | python -B studies/reuse/cardiac.py |
| Which pairs benefit from the chosen links? | NHIS 2024, 42 programs, 720 assignments per program and two solvers | `python -B studies/reuse/check_placement.py` |
| Do the endpoint definitions and example match the records in the archive? | Artificial control cases, recorded choices, policy comparisons and job accounting | `python -B -m unittest discover -s tests -v` |

A single command, `python -B reproduce.py --all`, verifies checksums, checks the NHANES scoring formulas, runs the aggregate replays and assignment checks, runs both examples and draws the [result figures](../figures/). Run unit tests separately. The command stops on a missing file or a failed numerical check. Installation needs Python packages, but the commands then run offline. Avoid Python's `-O` flag, which removes assertions.

## How to interpret the contrasts

**Four surveys.** We use matched differences within each block. Each model supplies its own count distribution for the maximum entropy comparison. The [factorial analysis](../studies/factorial/) reaggregates saved program scores and pair errors. It runs offline without generating records, refitting the joint distributions or contacting a model provider. The survey microdata stay outside the release. The single new evaluation survey was HINTS. Earlier studies in this package use separate designs.

**Within a program.** Keep the program's generated distributions in each group. Partition the measurements into blocks. Preserve the empirical distribution inside each block and treat the blocks as independent. Recompute the scientific estimate against the same measured reference. In the screening example, multiplying the probability polynomials for the blocks gives the count distribution without a random shuffle. The regression calculation uses the covariance matrix implied by the control. These changes isolate a set of dependencies. Several model parameters can produce the same dependence.

**Across priorities.** Hold the initial program, evidence and analyses fixed. Change which question the agent should prioritize. Compare errors within each editing condition. In a separate experiment the agent selects among finished candidates. Program edits and selections answer different questions. See the [adaptation study](../studies/adaptation/) for the handling of invalid candidates and body mass index consistency.

**Within a survey.** Group rates and adjusted coefficients are averaged across draws before taking absolute differences. Only then are errors averaged over groups or endpoints and programs. Three draws from one model do not represent three independent designs. NHANES resamples the reference participants within groups. NHIS 2023 resamples paired draft blocks and keeps the reference fixed.

**Across planned uses in 2024.** The [selection and reuse replay](../studies/reuse/) starts from aggregate model probabilities. It reconstructs synthetic estimates with the archived seeds and computes exact probabilities as a sensitivity check. Candidate labels rotate in three orders within each of six sets. The comparisons first average over orders, then over sets. Pair and count errors each get half the weight. `outputs/reuse.json` contains both sets of scores and the mean job costs for each policy. Each survey supplies a single fixed reference. Program sets may share candidates.

**Within a count distribution.** The post hoc NHIS 2024 comparison in Figure 19 and Table 17 takes each model's deviations from a one-factor Gaussian distribution and reassigns them across six conditions. It restores each model's six individual probabilities and full count distribution in each age group. Each program supplies its own comparison. Both numerical solvers verify the original errors, means over all 720 arrangements, ranks and ties. The 30 unrestricted programs share one fixed survey reference.

## Evidence boundaries

The main experiments used separate sessions of GPT-6.1 Sol. Investigators chose fields, assembled input summaries and specified the evaluation rules. The model saw no evaluation rows. Older NHANES experiments had already used those cycles. The NHIS 2023 questions and code were fixed before opening the later-year analysis. NHANES and the earlier NHIS study report unweighted complete-case results. The separate 2024 comparisons normalize survey weights within age groups and give these groups equal weight when calculating error.

This package covers the earlier NHANES and NHIS core studies and the three 2024 selection studies. The two executable examples rerun recorded programs VS12 and 1X. Replays begin with aggregate statistics and model decisions, with a separate optional local verification of the NHIS 2023 reference. New model calls, unrestricted code execution and original participant records are outside this package. Additional checks score the earlier adult and pediatric tables and selected outcomes in the four medical applications. See the study-specific guides for the tests and estimands included in each replay.

## Files and provenance

- [NHANES inputs, eligibility and variable definitions](../studies/nhanes/SOURCES.md) and [source requests](../studies/nhanes/prompts/).
- [NHIS sources and controls](../studies/nhis/) and [prompt templates](../studies/nhis/prompts.json).
- [Recorded candidate decisions](../studies/adaptation/data/choices.csv) and [candidate summaries](../studies/adaptation/data/candidates.csv).
- [2024 model laws and decisions](../studies/reuse/studies.json), [requests](../studies/reuse/requests.json) and [NHIS job ledger](../studies/reuse/jobs.json).
- [File hashes](../checksums.json) cover the released code, inputs and documentation. Hashes check for differences from this copy. They do not attest to the scientific validity of an assumption.

Please cite the paper and original data providers when referring to the results. Consult the original data sources for applicable terms. Keep any downloaded participant data outside the repository.
