# Appendix adaptation draws

The [manifest](manifest.csv) identifies the final synthetic draws for the [adaptation experiments](../../studies/adaptation/README.md). These draws use the same 60 field definitions as the [main NHANES dictionary](../nhanes/nhanes_60_fields.csv). Its observed range columns apply only to the main 54 tables. The adaptation experiments use different models and seeds. No final adaptation CSV is byte-identical to any of the 54 main draws or any other final adaptation CSV.

| Experiment | Drafts | Executable programs | Tables | Synthetic rows |
|---|---:|---:|---:|---:|
| Editing | 12 | 72 | 216 | 901,152 |
| Selection | 12 | 35 | 105 | 438,060 |

These counts include three draws per program. Each table has 4,172 records and a local synthetic row index. Each experiment reuses simulated field values within draft, age, sex and seed. Never pool draws as independent observations. The models used earlier survey summaries and published statistics. The later survey supplied the evaluation sample size and reference estimates. No participant records enter the generators. The simulation carries no formal privacy guarantee. Do not attempt individual linkage or use it for patient care.

## Reading a file name

The first number is the one-based draft number, followed by the program and seed. Editing codes combine permission to retune parameters (P) or rewrite the function (F) with screening priority (A), regression priority (B) or equal priority (G). Selection codes denote retuning (R) and two alternative proposals (X and Y). Draft 6 has no executable X candidate. No draw replaced that missing candidate. Use the [choice ledger](../../studies/adaptation/data/choices.csv) to identify which programs the agent selected. A program can serve several choices.

**Known limitation.** Editing assigned height, weight and BMI separately. BMI differed from weight divided by squared height in metres by more than 0.5 kg/m² in 362,714 of 901,152 rows (40.25%). Preserve these discrepancies for replication. Selection derived weight from height and BMI.

## Offline checks

Run from this directory in the replication repository.

    python -B verify.py

This checks coverage against the aggregate files in the repository using the Python standard library. It does not check row files. With the included editing and selection directories beside the manifest, use the repository dependencies and run:

    python -B verify.py --rows

This verifies both gzip and original CSV hashes, file sizes, schema, category codes and row indexes. It computes six screening percentages and 24 standardized regression coefficients per table and compares them with the archive to absolute tolerance 1e-8. Other diagnostics in the archive are outside this check. For the reported model comparisons, run the [aggregate replay](../../studies/adaptation/replay.py).
