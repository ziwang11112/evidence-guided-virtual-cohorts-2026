# NHIS transfer | Simulated chronic conditions and access to care

These tables are model outputs for statistical research. They contain no source respondent rows. The [study description](../../studies/nhis/README.md) documents the agent's decisions and the evaluation. This experiment is separate from the six-item NHIS comparison in the main four-survey study.

## What the agent received

The study team supplied unweighted summaries from 26,014 complete [2022 sample adult interviews](https://www.cdc.gov/nchs/nhis/documentation/2022-nhis.html), background from Boersma et al. and Ward, and the requested size of 27,525 from the [2023 sample adult file](https://www.cdc.gov/nchs/nhis/documentation/2023-nhis.html). The [evidence](../../studies/nhis/data/evidence.txt) specifies six groups by age band and sex. The host scaled group sizes and category counts from 2022 by largest remainders. The agent designed an age sampler and scores for assigning categories. Neither ages nor individual responses were imported from the survey. These simulations describe a complete-case study design. They do not yield nationally weighted prevalence estimates.

## Files and interpretation

- [Field dictionary](fields.csv) gives the 20 fields in order after the local row index. The index runs from 0 through 27,524 in each file. It does not identify a survey participant. The binary recoding is 1 for yes and 0 for no. A current asthma report requires both a history of asthma and a report of still having asthma. Age 85 includes older ages.
- [Manifest](manifest.csv) maps each of the 108 final program and seed combinations to one compressed CSV. Paths are relative to this directory. The original frozen CSV and the uncompressed release have the same SHA-256. The file hash covers the compressed bytes.
- The study used 12 draft blocks (00 through 11). For each block, G gave both uses equal priority, A prioritized multiple conditions and B prioritized cost barriers. Each of these 36 submissions has three seeds. Some edits produced identical results. Only 42 CSVs differ byte for byte, for 1,156,050 rows across distinct files. Keep all 108 assignments when reproducing the planned comparisons. A repeated assignment is not an additional independent study or a new person.

Within each of six groups, A measures at least two of eight chronic conditions (fields 3 through 10) and B measures either cost barrier among those meeting A. Secondary outcomes are at least three conditions and overnight hospitalization among those meeting A. [Endpoint code](../../studies/nhis/endpoints.py) computes the rates and controls.

## Offline replay

From the repository root with NumPy and pandas installed, run

    python -B synthetic/access/verify_access.py
    python -B studies/nhis/replay.py

The first command checks all file hashes, dimensions, codes, the 108 assignments and 54 values per assignment against [archived draw summaries](../../studies/nhis/data/draws.csv). The values include six group sizes and 48 rates. The second replays the study comparisons. To unpack a separate CSV for every assignment, use a fresh directory.

    python -B synthetic/access/verify_access.py --expand outputs/nhis-access

This reproduces the analyses from frozen simulations without rerunning language model calls.

## Sources and scope

Source of survey information: CDC, National Center for Health Statistics, National Health Interview Survey, 2022 and 2023 public sample adult files. No endorsement by the U.S. Government, HHS or CDC is implied, including by these links. See the [NCHS Data User Agreement](https://www.cdc.gov/nchs/policy/data-user-agreement.html) and [release guidance](../USE.md). The original experiment kept individual and generated tables local. This subsequent distribution includes only fully simulated final draws. No identification, identifiable linkage or evaluation of NCHS disclosure methods is permitted. These are simulated records, without any formal privacy guarantee or individual medical interpretation.
