# Medical label experiment

These synthetic data support the label comparison in Figure 3A. The three arms are specific to this follow-up. Their letters have different meanings from those in the main four-arm study.

| Arm | Information shown to the agent |
| --- | --- |
| C | Medical descriptions matched to the numerical inputs |
| I | Neutral item IDs |
| S | Medical descriptions reassigned to different numerical inputs |

Within each of six blocks per survey, all three programs used the same numerical evidence and input order. The agent chose associations in a pairwise log-linear model. The evaluator calibrated the model to the supplied current single-item rates. The evidence comprised six earlier item rates, one earlier rate for any positive response and six current item rates per age band. All four survey references were already known to the research team. This study tests the effect of descriptions on previously examined surveys.

## Reading the tables

Four surveys, six blocks and three arms give 72 programs. Each program has three draws of 90,000 synthetic records, for 216 compressed CSV files. The 19,440,000 rows are simulation draws. No individual survey records were used as generator inputs. These data do not describe individual respondents.

In each file the first column is the age band, followed by six binary items. A value of 1 denotes yes. Files contain 30,000 rows per band. See [survey fields](../survey_fields.csv) for the field definitions. **The CSV headers always follow the original numerical field meanings**, including arm S. For example, the HINTS glucose item represents a reported history of diabetes or high blood sugar. It is not a blood glucose measurement.

- [Manifest](manifest.csv) gives program, seed, dimensions, path relative to the synthetic directory, and SHA-256 checksums for the archived array, exported CSV and compressed file.
- [Models](models.json) contains calibrated probabilities per age band in binary order 000000 through 111111, with the first listed field as the most significant bit. The numerical and description slots record the prompt order and label assignment. The latter is null for neutral IDs.
- [Scores](scores.csv) reports mean absolute error in percentage points. The sampled estimates are averaged over three seeds before calculating errors. Pair error averages 45 survey comparisons per program. Count error averages six comparisons for two thresholds (at least two and at least three positive answers). The two exact errors use model probabilities without resampling.

## Offline verification

Run from the repository root with NumPy installed. The original sampling environment used NumPy 2.4.5.

    python -B synthetic/verify_labels.py
    python -B synthetic/verify_labels.py --export outputs/label-replay

The first command resamples the models and matches every released row, the frozen array hashes and 432 error estimates using the [survey reference summaries](../survey_references.csv). The second rebuilds all tables in a separate folder without reading the released CSVs. It refuses to overwrite existing files. Gzip encoders can differ across systems. Compare the uncompressed CSV and frozen array checksums for regenerated files.

The commands replay sampling from fixed distributions. They do not invoke a language model or rerun the original model-design sessions. The interaction permutation analyses in Figures 3B and 3C are separate calculations.
