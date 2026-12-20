# Synthetic NHANES tables · field guide

[The field dictionary](nhanes_60_fields.csv) describes 60 simulated variables in file order. Columns labeled `synthetic_min` and `synthetic_max` give the extremes across all 54 final tables, rounded to eight significant digits. These values describe model outputs only. They do not define clinical ranges.

## File structure

Each of 18 programs produced three draws of 4,172 synthetic records, for a total of 225,288 rows across simulations. Analyze draws separately. For the paper's error comparisons, average each estimate over the three draws of a program before calculating absolute error. Repeated simulation does not increase the number of surveyed people.

The tables have a leading `row_id` running from 0 to 4,171. This local index starts over in each draw. It has no relationship to a survey participant identifier. Field positions in the dictionary start after this index. All 60 variables are numeric or numerically coded. All 54 tables have complete, finite values and valid category codes.

## Interpretation

- Binary history and lifestyle responses use 1 for yes and 0 for no. The reference recoding maps NHANES response codes 1 and 2 to 1 and 0 respectively. For diabetes history (`DIQ010`), borderline responses also map to 0. History fields represent survey responses, distinct from laboratory measurements.
- The survey's race and Hispanic origin category 7 is valid. Age covers 20 to 79 years. The reference analysis excludes refused, unknown and missing responses and requires complete data for all 60 variables.
- Blood pressure fields represent the mean of the first three readings in the reference study. The synthetic tables contain the two summary values only. Serum glucose and triglycerides have no fasting restriction.
- The simulations retain the original output, including extreme values and 14 rows in which HDL exceeds total cholesterol. The field dictionary records measurement definitions. It does not imply that generated combinations are medically valid.

## Evidence and privacy

The programs used aggregate profiles from [NHANES 2013–14](https://wwwn.cdc.gov/nchs/nhanes/continuousnhanes/default.aspx?BeginYear=2013) and published summaries from [Hu et al.](https://doi.org/10.3389/fnut.2022.899780) and [Flegal et al.](https://pmc.ncbi.nlm.nih.gov/articles/PMC11197437/). The [NHANES 2015–16](https://wwwn.cdc.gov/nchs/nhanes/continuousnhanes/default.aspx?BeginYear=2015) complete-case sample supplied the target size and the unweighted evaluation reference. The dictionary links to both cycles' official component codebooks.

The generator received no individual survey records. Synthetic combinations may be unique or resemble real people. No formal differential privacy guarantee applies. Use the tables for statistical research. Do not attempt to identify or link individuals. They support neither individual medical decisions nor nationally representative prevalence estimates.
