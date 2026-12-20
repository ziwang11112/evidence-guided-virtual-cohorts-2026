# Hospital admissions after myocardial infarction

**Simulations for research evaluation.** Each CSV contains 1,700 artificial rows and 54 simulated fields. The row counter starts at zero within each draw. It carries no persistent patient identity. The programs used published single-variable summaries and field descriptions. They received no patient rows, observed covariates or identifiers. The measured comparison uses the same hospital population as the summaries. It tests recovery of unreported combinations within that population, without testing transport to another setting.

## Contents and use

- [Manifest](manifest.csv) lists all 18 final programs, three seeds each, archive and uncompressed CSV SHA-256 values, and the six frozen synthetic percentages. R requested a table, S requested a model design, and T also named the co-occurrence analysis. Each arm has six programs. The 91,800 rows include repeated simulations of the same setting.
- [Dictionary](fields.csv) maps the 54 modeled fields to source columns, units and codes. All fields use `-999` for missing values. A recorded zero stays zero, including for blood pressure. Use `row_id` only for row order.
- [Reference percentages](references.csv) summarize the six pairs in the 1,636 admissions with all four histories available. No original records are distributed.
- Run `python -B verify.py` from this directory with Python, NumPy and pandas. The script verifies both sets of hashes, the schema and all 324 pair estimates. It replays analysis of stored draws offline. It does not call an agent or train a generator.

The pair indices 0, 1, 2 and 3 correspond to prior infarction, essential hypertension, diabetes and heart failure. For each draw keep rows with all four histories and code positive values as present. Compare each joint percentage with the product of the two simulated marginal proportions multiplied by 100. Average each estimator across three seeds per program before computing absolute differences from the measured percentages. Average those differences across pairs and programs. The overall mean absolute errors are 1.05 percentage points for joint counting and 1.23 for the product. These checks do not establish clinical validity of individual profiles or formal privacy guarantees. Do not use these draws to identify people or guide care.

## Source and changes

S. E. Golovenkin, Alexander Gorban, Evgeny Mirkes, V. A. Shulman, D. A. Rossiev, P. A. Shesternya, S. Yu. Nikulina, Yu. V. Orlova and M. G. Dorrer (2020). [Myocardial infarction complications Database, version 3](https://doi.org/10.25392/leicester.data.12045261.v3). University of Leicester. [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). See the accompanying [study](https://doi.org/10.1093/gigascience/giaa128).

We selected and paraphrased field definitions, simulated new records from aggregate evidence and calculated separate aggregate reference percentages. Credit for the underlying material does not imply endorsement of these simulations.
