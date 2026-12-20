# 2024 program selection and reuse

This directory contains all three simulated draws for every program in the [2024 selection and reuse studies](../../studies/reuse/README.md). The ZIP or repository root must include [the model probabilities and seeds](../../studies/reuse/studies.json) and [the field definitions](../survey_fields.csv).

| Survey | Programs | Draws | Distinct frozen arrays | Age bands in years |
| --- | ---: | ---: | ---: | --- |
| BRFSS 2024 | 12 | 36 | 24 | 18–44, 45–64, 65+ |
| NSCH 2024 | 12 | 36 | 36 | 6–9, 10–13, 14–17 |
| NHIS 2024 | 42 | 126 | 111 | 18–44, 45–64, 65+ |

BRFSS and NSCH reuse the B1–B6 and D1–D6 programs with 2024 inputs. These are different draws from the earlier 2023 study. For NHIS each of six panels includes programs for pairs (P), counts (C), both tasks (X, Y and Z), a multifactor request (M) and a single-factor request (S). The study team designated X for reuse before selection.

## Tables

Each compressed CSV preserves the original order of 30,000 simulated responses per age band. Read the age_band column as text. Each of the six remaining columns uses 1 for yes and 0 for no. The simulated records have no individual identifiers or survey weights. The 17,820,000 rows represent Monte Carlo draws. They do not represent that many people. Identical arrays can arise under different program labels with shared seeds. All 198 runs are kept to reproduce the program comparisons.

The [manifest](manifest.csv) records each study, program and seed, checksums for the CSV and compressed file, and the original filename and checksum of the binary NumPy array. The original array has dimensions 3 × 30,000 × 6, with age bands in the order shown above. The CSV adds the age band explicitly.

## Replay

Run from the repository root with Python and NumPy.

    python -B synthetic/reuse/replay_draws.py
    python -B synthetic/reuse/replay_draws.py --export outputs/reuse-replay
    python -B studies/reuse/replay.py

The first command resamples the archived model probabilities, verifies every released CSV row against those draws, checks all 198 original NumPy file hashes and recomputes 10,098 recorded age-specific percentages. Those consist of 15 pairs and two count thresholds per age band. The second command recreates both the original arrays and the CSVs without reading the released draws. It refuses to overwrite files. Compare uncompressed CSV hashes across gzip implementations. The third command reproduces the selection and timing comparisons from the archived estimates and decisions. No calls to a model or individual survey records are required.
