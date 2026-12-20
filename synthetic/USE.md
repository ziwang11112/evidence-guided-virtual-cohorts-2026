# Scope, sources and responsible use

The team generated the rows in this directory for statistical research. They are simulated draws. No row corresponds to an identified respondent, patient, index in a source survey or treatment recommendation. Cite the study, original data providers and survey cycles when reusing the analyses.

## Inputs and boundaries

| Survey and source | What informed the simulations | Relevant guidance |
|---|---|---|
| CDC Behavioral Risk Factor Surveillance System (BRFSS) | [Okoro et al., 2016 estimates](https://doi.org/10.15585/mmwr.mm6732a3) and [2023 adult survey](https://www.cdc.gov/brfss/annual_data/annual_2023.html). Historical item denominators and geographic coverage can differ. | [CDC BRFSS FAQ, question 14](https://www.cdc.gov/brfss/about/brfss_faq.htm) and [CDC attribution](https://www.cdc.gov/other/agencymaterials.html) |
| National Survey of Children's Health (NSCH), HRSA Maternal and Child Health Bureau and U.S. Census Bureau | Public caregiver reports in [2022](https://www2.census.gov/programs-surveys/nsch/technical-documentation/methodology/2022-NSCH-FAQs.pdf) and [2023](https://www2.census.gov/programs-surveys/nsch/technical-documentation/methodology/2023-NSCH-FAQs.pdf). Children aged 6–17 are represented by age bands. | See the linked FAQ on statistical analysis, reporting and respondent protection. |
| CDC National Center for Health Statistics (NCHS), National Health Interview Survey (NHIS) | Public sample adult files for [2023](https://www.cdc.gov/nchs/nhis/documentation/2023-nhis.html) and [2024](https://www.cdc.gov/nchs/nhis/documentation/2024-nhis.html). | [NCHS Data User Agreement](https://www.cdc.gov/nchs/policy/data-user-agreement.html) |
| National Cancer Institute (NCI), Health Information National Trends Survey (HINTS) | HINTS 6 (2022) and HINTS 7 (2024) public files. The glucose item asks about reported diabetes or high blood sugar. | [NCI public use guidance](https://hints.cancer.gov/data/download-data.aspx) |
| CDC NCHS, National Health and Nutrition Examination Survey (NHANES) | [2013–14 summaries and published results](../studies/nhanes/SOURCES.md) informed simulation. The 2015–16 complete sample provided the target size and evaluation summaries. | [NCHS Data User Agreement](https://www.cdc.gov/nchs/policy/data-user-agreement.html) and [NHANES citations](https://wwwn.cdc.gov/nchs/nhanes/NhanesCitation.aspx) |

The government agencies are data sources. They did not produce these synthetic tables. No endorsement by the U.S. Government, HHS, CDC or any other provider is implied. Links to other sites do not imply endorsement of their content. Source terms continue to govern source materials. This release grants no blanket license over third-party data.

## Disclosure review

* In the four surveys the model receives group summaries. It defines probabilities over six binary responses in each age band. Sampled rows are random draws from those probabilities. Model inputs and joint survey references can concern the same respondents. These comparisons assess withheld joint summaries within surveys.
* In NHANES the 18 final programs use group profiles and literature, a study description, sample size and random seeds. The generator receives no observed rows. It may assign rare combinations or produce implausible biomarker values. The index restarts for every table.
* We verified inputs and the schema, screened for identifiers and free text, validated codes and checked every released draw against its frozen record. No names, addresses, contact details, raw survey identifiers, individual weights, locations or free-text histories are included in the synthetic tables. No source microdata, correspondence, author identities, provider credentials or human ratings are included in this release.
* The reference file reports broad age-band percentages, never measured subject rows or measured cell headcounts. A rare simulated pattern is a model output. A small simulated frequency cannot be read as a count of survey respondents. For HINTS, the last three columns give jackknife standard errors in percentage points, relative standard errors in percent and a precision warning above 30%. Five of 51 HINTS estimates trigger that descriptive warning. It is an author diagnostic. Do not interpret it as a disclosure rule or a test of bioscientific validity.

## Limits

Use these resources for statistical research and reporting. Do not attempt identification, link records to identifiable information, use rows to infer facts about a person, or study the disclosure protections of NCHS files. Follow each provider's instructions if an identity becomes apparent. Neither an individual linkage study nor a formal differential privacy analysis was performed. We make no guarantee of privacy under arbitrary auxiliary information. The tables support reproducibility of the reported simulations, not patient-level diagnosis or estimates of population denominators.

The original experiments retained generated files locally. The later distribution review covers only the fully simulated final draws inventoried here. Authorizations for other data, including restricted input studies, are separate. Excluded experiments, exploratory drafts, calibration checks, individual survey files and derived rows tied to real individuals remain outside this distribution.
