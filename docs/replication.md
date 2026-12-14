# Paper to code

## Pick a starting point

| Question | Evidence and unit of comparison | Command from the root |
|---|---|---|
| Can I generate and analyze the example in Figure 1? | One reviewed sampling program, three fixed seeds | `python -B examples/screening.py` |
| What changes if I preserve only selected relationships? | NHANES, 18 final programs, six groups, Table 1 and Figures 3–4 | `python -B studies/nhanes/replay.py` |
| Do model decisions change when the request changes? | NHANES, 12 paired drafts, Figures 2 and 10 | `python -B studies/adaptation/replay.py` |
| Does modeling one relationship help another survey task? | NHIS, 12 paired drafts, Figure 5 | `python -B studies/nhis/replay.py` |
| Do the endpoint definitions and example match the records in the archive? | Artificial control cases, the Figure 1 listing and the Figure 2 choices | `python -B -m unittest discover -s tests -v` |

A single command, `python -B reproduce.py --all`, verifies checksums, checks the NHANES scoring formulas, runs all three aggregate replays, generates the example and draws the [result figures](../figures/). Run unit tests separately. The command stops on a missing file or a failed numerical check. Installation needs Python packages, but the commands then run offline. Avoid Python's `-O` flag, which removes assertions.

## How to interpret the contrasts

**Within a program.** Keep the program's generated distributions in each group. Partition the measurements into blocks. Preserve the empirical distribution inside each block and treat the blocks as independent. Recompute the scientific estimate against the same measured reference. In the screening example, multiplying the probability polynomials for the blocks gives the count distribution without a random shuffle. The regression calculation uses the covariance matrix implied by the control. These changes isolate a set of dependencies. Several model parameters can produce the same dependence.

**Across priorities.** Hold the initial program, evidence and analyses fixed. Change which question the agent should prioritize. Compare errors within each editing condition. In a separate experiment the agent selects among finished candidates. Program edits and selections answer different questions. See the [adaptation study](../studies/adaptation/) for the handling of invalid candidates and body mass index consistency.

**Within a survey.** Group rates and adjusted coefficients are averaged across draws before taking absolute differences. Only then are errors averaged over groups or endpoints and programs. Three draws from one model do not represent three independent designs. NHANES resamples the reference participants within groups. NHIS resamples paired draft blocks and keeps the reference fixed.

## Evidence boundaries

The main experiments used separate sessions of GPT-6.1 Sol. Investigators chose fields, assembled input summaries and specified the evaluation rules. The model saw no evaluation rows. Older NHANES experiments had already used those cycles. The NHIS questions and code were fixed before opening the later-year analysis. Both studies report unweighted complete-case results. Neither comparison establishes population prevalence.

This package covers the main survey experiments. The executable example starts with one recorded model. Replays begin with aggregate statistics and model decisions, with a separate optional local verification of the NHIS reference. New model calls, unrestricted code execution and raw or generated participant files are outside this package. The additional medical studies in Section 5 and supplementary figures 6–9 are outside the automated replay.

## Files and provenance

- [NHANES inputs, eligibility and variable definitions](../studies/nhanes/SOURCES.md) and [source requests](../studies/nhanes/prompts/).
- [NHIS sources and controls](../studies/nhis/) and [prompt templates](../studies/nhis/prompts.json).
- [Recorded candidate decisions](../studies/adaptation/data/choices.csv) and [candidate summaries](../studies/adaptation/data/candidates.csv).
- [File hashes](../checksums.json) cover the released code, inputs and documentation. Hashes check for differences from this copy. They do not attest to the scientific validity of an assumption.

Please cite the paper and original data providers when referring to the results. Consult the original data sources for applicable terms. Keep any downloaded participant data outside the repository.
