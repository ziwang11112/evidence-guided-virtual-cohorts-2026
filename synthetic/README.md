# Synthetic biomedical data

Start with a [60-field table](nhanes/synthetic_VR02_133021.csv.gz), the [dictionary](nhanes/nhanes_60_fields.csv) and the [screening example](../examples/README.md). All 558 tables are complete final simulation draws for the three experiments below. No patient or respondent records are distributed. Review the [source terms and privacy notes](USE.md) before reuse.

| Experiment | Final programs | Tables | Simulated rows | Fields | Files |
|---|---:|---:|---:|---|---|
| Four surveys, medical descriptions and model choice | 96 | 288 | 25,920,000 | Age band and 6 binary responses | [Tables](surveys/) · [Design](../studies/factorial/README.md) |
| Four surveys, assignment of medical descriptions | 72 | 216 | 19,440,000 | Age band and 6 binary responses | [Tables and design](labels/README.md) · [Figure 3](../studies/mechanism/README.md) |
| NHANES, screening and regression | 18 | 54 | 225,288 | Local row index and 60 simulated fields | [Tables and guide](nhanes/) · [Study](../studies/nhanes/README.md) |

These **45,585,288 draws** come from 186 programs, each sampled at three seeds. Analyze the tables separately. Average the three estimates for each program before computing the error. Combining rows across programs would conceal modeling differences and overstate the evidence.

## Reproduce the results

Download the repository, unpack it and run these commands from its root in a Python 3.12 environment. After installation, all checks run offline.

~~~sh
python -m pip install -r requirements.txt
python -B synthetic/verify_rows.py
python -B synthetic/verify_labels.py
~~~

The first script rebuilds every main survey draw from its model and seed, checks the six responses in order and recovers the original array hashes. It also reads the 54 NHANES tables and recalculates 118 screening and regression statistics per draw. The second script rebuilds the label experiment and checks the estimates in Figure 3A. Run `python -B reproduce.py --all` to check the whole package and render the plots.

The survey programs are represented by their final probability tables. Replaying these models does not rerun language model calls. For NHANES the package includes [archived program listings](../studies/nhanes/programs/), [analysis code](../studies/nhanes/scoring.py) and a [runnable VS12 example](../examples/screening.py). The default verification scores all 54 saved outputs without executing the other archived model responses.

## Open a table

Each `.csv.gz` file contains a single UTF-8 CSV with a header. The [main and NHANES manifest](manifest.csv) and [label manifest](labels/manifest.csv) list paths relative to this directory. Use experiment, program and seed together as the identifier. Arm codes are local to each experiment. The field count excludes the age band or row index. Checksums cover the compressed file, uncompressed CSV and original frozen file (survey array or NHANES CSV).

~~~python
from pathlib import Path
import pandas as pd

folder = Path("synthetic")
index = pd.read_csv(folder / "manifest.csv")
draw = index[index["path"].str.startswith("surveys/HINTS/")].iloc[0]
table = pd.read_csv(folder / draw["path"])
middle = table[table.age_band == "45-64"]
print(draw.program, draw.seed, 100 * (middle.glucose & middle.blood_pressure).mean())
~~~

~~~r
index <- read.csv("synthetic/manifest.csv")
path <- index$path[startsWith(index$path, "nhanes/")][1]
draw <- read.csv(gzfile(file.path("synthetic", path)))
dim(draw)  # 4172 rows, 60 fields plus a local index
~~~

## Interpret the variables

* **Surveys.** See [item wording and order](survey_fields.csv). Every table includes 30,000 simulated responses for each of three age bands. BRFSS, NHIS and HINTS use 18–44, 45–64 and 65+ years. NSCH uses 6–9, 10–13 and 14–17 years. Equal allocation allows age-specific comparisons. It does not represent the population age distribution. HINTS glucose indicates a self-reported history of diabetes or high blood sugar.
* **Models.** [Main probabilities](survey_models.json) and [label probabilities](labels/models.json) use patterns 000000 through 111111 with the first response as the highest bit. [Main pattern counts](survey_counts.csv) count simulated draws. [Survey references](survey_references.csv) contain weighted percentages for 15 pairs and two thresholds per age band. Only HINTS has precision columns here. Blank standard errors indicate missing information.
* **NHANES.** See [units, code meanings and observed simulation ranges](nhanes/nhanes_60_fields.csv). The complete output includes all 14 simulated rows with HDL above total cholesterol. They are retained for reproducibility. Evaluate these anomalies before using a cholesterol-derived outcome.
* **Release boundary.** This inventory covers the three listed experiments. Other case studies, development drafts, tables that retain real covariates, source microdata and reviewer responses are outside this data release.
