# NHANES H to I · source ledger and eligibility

This is an experiment in temporal reuse of a wide survey. The methods combine selected published evidence with a controlled statistical release that we computed from an earlier cycle. They do not estimate the US adult population. Official cycle pages [2013–14](https://wwwn.cdc.gov/nchs/nhanes/continuousnhanes/default.aspx?BeginYear=2013) and [2015–16](https://wwwn.cdc.gov/nchs/nhanes/continuousnhanes/default.aspx?BeginYear=2015) link the data and codebooks. The access ledger [input manifest](data/INTAKE.json) lists the URL, bytes, SHA-256 digest and acquisition route for each of 26 transport files and 26 documentation files. All participant data remain local. Individual files can be obtained from the CDC by the researcher.

## Sample definition

One row per SEQN, unique and nonmissing in every file. Join on the demographic file separately by cycle. Restrict to adults aged 20 to 79. Use complete cases after recoding. Include everyone meeting this rule, no pregnancy-specific exclusion. The earlier cycle contributes 4,208 of 5,417 eligible adults. The later cycle contributes 4,172 of 5,343. Both have been used in the larger project. No participant identifiers, measurements or later-cycle target results were passed to constructors. The coordinator examined missing counts and dimensions before locking the experiment.

| Domain | Fields | Coverage |
|---|---:|---|
| Demographic variables | 4 | Age, sex, self-reported race/Hispanic origin, education |
| Lifestyle | 6 | Ever smoked ≥100 cigarettes, vigorous and moderate work, active transport, vigorous and moderate recreation |
| Diagnoses | 16 | 14 MCQ history fields plus self-reported high blood pressure and diabetes |
| Anthropometry | 5 | BMI, waist, height, weight, arm circumference |
| Examination | 3 | Systolic and diastolic pressure, pulse |
| Lipids and glycemia | 3 | Total cholesterol, direct HDL, glycohemoglobin |
| Hematology | 7 | White and red cell counts, hemoglobin, MCV, RDW, platelet count and mean platelet volume |
| Chemistry | 16 | Liver, renal, electrolyte, glycemic and lipid measures in survey units |

[schema](data/SCHEMA.json) retains all CDC labels and missing counts. The [evidence packet](prompts/evidence.txt) records units and variable coding. Dichotomous responses 1 and 2 become 1 and 0 respectively. DIQ010 code 3 means borderline, assigned to 0 for this analysis. Refused, unknown and missing responses are excluded. RIDRETH3 code 7 is valid. The mean of the first three pressure readings requires all three, retains zero diastolic measurements and does not substitute a fourth reading. See the [BPX codebook](https://wwwn.cdc.gov/Nchs/Data/Nhanes/Public/2015/DataFiles/BPX_I.htm). Refrigerated serum glucose and triglycerides have no fasting restriction. Check chemistry and hematology method notes before reusing slopes. The [CBC_H note](https://wwwn.cdc.gov/Nchs/Data/Nhanes/Public/2013/DataFiles/CBC_H.htm) discusses changes from the preceding 2011–12 cycle. The [BIOPRO_I note](https://wwwn.cdc.gov/Nchs/Data/Nhanes/Public/2015/DataFiles/BIOPRO_I.htm) covers cycle-specific laboratory instrumentation. There is no assumption that laboratory methods agree perfectly.

## What the agent could see

1. Single-field profiles from the earlier cycle stratified by sex and three 20-year age bands, including the group counts. Continuous variables use mean and sample SD. Categories use percentages. This controlled release is provided in the [evidence packet](prompts/evidence.txt). It does not provide any person-level pairings of the risk indicators.
2. [Hu et al. 2022, Methods and Table 1](https://doi.org/10.3389/fnut.2022.899780). Counts by BMI and HDL category among selected 20–60 year olds across 2005–14, with a common 49 mg/dL split. Each BMI column adds to its denominator. The analysis uses a different sex-specific HDL definition. The text refers to six cycles but lists five. We use the stated year span. The smoking row and hypertension definition were not imported.
3. [Flegal et al. 2016, Table 3](https://pmc.ncbi.nlm.nih.gov/articles/PMC11197437/#T3). Adjusted obesity odds ratios for education and smoking in the earlier cycle, sex specific, weighted. The panel combines former and current smoking, which have distinct odds ratios in the article. A weighted adjusted odds ratio is not an unadjusted probability. Study populations overlap with the earlier-cycle profiles. The papers do not contain the evaluation cycle.
4. The target field list, codes, survey cycle and row count. The named-use request additionally gives the planned clustering rule and a broad regression question. The 24 specific predictor–outcome pairs remain evaluator choices.

The four markers form an operational research count. Cardiometabolic studies use related cutoffs with different inclusion criteria and event definitions, for example [CDC Preventing Chronic Disease 2017](https://www.cdc.gov/pcd/issues/2017/16_0438.htm). This project does not diagnose metabolic syndrome. The endpoint is simultaneous threshold crossing in these complete records. Differences in eligibility, earlier study definitions and treatment status limit clinical interpretation.
