# Scientific Agents as Generative Model Designers for Biomedical Data Synthesis

**[Open the replication repository](https://github.com/ziwang11112/evidence-guided-virtual-cohorts-2026/tree/kdd-artifact)** · [Download code and data](https://github.com/ziwang11112/evidence-guided-virtual-cohorts-2026/archive/refs/heads/kdd-artifact.zip) · [View the verified run](https://github.com/ziwang11112/evidence-guided-virtual-cohorts-2026/actions/runs/50568889052)

How should a scientific agent pair measurements when studies report them separately? Our experiments follow a modeling decision from survey summaries and published evidence to an executable sampler, then test whether the relationship helps answer a medical question.

![A single draft edited into three candidate models for screening and regression](https://raw.githubusercontent.com/ziwang11112/evidence-guided-virtual-cohorts-2026/4adb875f80f61f34e1e74b9be0aa7568d15c9698/docs/agent-design.png)

*The same evidence led to three candidate programs. In this example the retuned factors gave the closest screening estimate, while the rank swaps gave the closest regression estimates.*

### Synthetic data and independent checks

The [data guide](https://github.com/ziwang11112/evidence-guided-virtual-cohorts-2026/tree/kdd-artifact/synthetic) covers **1,425 compressed CSV files** with 75,684,702 simulated rows, including repeated draws. The [inventory](https://github.com/ziwang11112/evidence-guided-virtual-cohorts-2026/blob/kdd-artifact/synthetic/inventory.csv) records checksums and failed outputs. Of the 1,425 files, 1,377 are distinct by decompressed content. These counts describe simulations. No original survey or patient records are distributed.

[Full package](https://github.com/ziwang11112/evidence-guided-virtual-cohorts-2026/archive/4adb875f80f61f34e1e74b9be0aa7568d15c9698.zip) · [Smaller package with 558 core tables](https://github.com/ziwang11112/evidence-guided-virtual-cohorts-2026/archive/cfb50c064166dd273262be8ecdf338e4642f5729.zip)

| Experiment | Tables | Resources |
|---|---:|---|
| Medical descriptions and model choice across four surveys | 288 | [Item definitions](https://github.com/ziwang11112/evidence-guided-virtual-cohorts-2026/blob/kdd-artifact/synthetic/survey_fields.csv) · [Results](https://github.com/ziwang11112/evidence-guided-virtual-cohorts-2026/tree/kdd-artifact/studies/factorial) |
| Correct, hidden or reassigned descriptions | 216 | [Label experiment](https://github.com/ziwang11112/evidence-guided-virtual-cohorts-2026/tree/kdd-artifact/synthetic/labels) · [Figure 3](https://github.com/ziwang11112/evidence-guided-virtual-cohorts-2026/tree/kdd-artifact/studies/mechanism) |
| NHANES screening and regression | 54 | [60-field dictionary](https://github.com/ziwang11112/evidence-guided-virtual-cohorts-2026/blob/kdd-artifact/synthetic/nhanes/nhanes_60_fields.csv) · [Data](https://github.com/ziwang11112/evidence-guided-virtual-cohorts-2026/tree/kdd-artifact/synthetic/nhanes) |

Additional experiments include [NHANES model editing and selection](https://github.com/ziwang11112/evidence-guided-virtual-cohorts-2026/tree/kdd-artifact/synthetic/adaptation), [NHIS access to care](https://github.com/ziwang11112/evidence-guided-virtual-cohorts-2026/tree/kdd-artifact/synthetic/access), [program reuse](https://github.com/ziwang11112/evidence-guided-virtual-cohorts-2026/tree/kdd-artifact/synthetic/reuse), [earlier survey models](https://github.com/ziwang11112/evidence-guided-virtual-cohorts-2026/tree/kdd-artifact/synthetic/earlier), [body composition](https://github.com/ziwang11112/evidence-guided-virtual-cohorts-2026/tree/kdd-artifact/synthetic/body), [metabolic screening](https://github.com/ziwang11112/evidence-guided-virtual-cohorts-2026/tree/kdd-artifact/synthetic/metabolic), [hospital admissions](https://github.com/ziwang11112/evidence-guided-virtual-cohorts-2026/tree/kdd-artifact/synthetic/hospital) and [follow-up visits](https://github.com/ziwang11112/evidence-guided-virtual-cohorts-2026/tree/kdd-artifact/synthetic/visits). The [release notes](https://github.com/ziwang11112/evidence-guided-virtual-cohorts-2026/blob/kdd-artifact/synthetic/USE.md) describe permitted uses, survey sources, uncertainty and privacy limitations. The package retains all final draws, including implausible simulated values.

### Run the paper's main experiments

Use Python 3.12 in a fresh environment. The dedicated `kdd-artifact` branch contains a standalone, offline replication package. It has a separate history from the development archive.

```sh
git clone --single-branch --branch kdd-artifact --depth 1 https://github.com/ziwang11112/evidence-guided-virtual-cohorts-2026.git biomedical-synthesis
cd biomedical-synthesis
python -m pip install -r requirements.txt
python -B reproduce.py --all
```

| Question | Start here |
|---|---|
| How did the agent link measurements? | [60-field worked example](https://github.com/ziwang11112/evidence-guided-virtual-cohorts-2026/tree/kdd-artifact/examples) |
| Why can a threshold change reverse the result? | [NHANES screening and regression](https://github.com/ziwang11112/evidence-guided-virtual-cohorts-2026/tree/kdd-artifact/studies/nhanes) |
| Does a different research priority change the model? | [Editing and selection](https://github.com/ziwang11112/evidence-guided-virtual-cohorts-2026/tree/kdd-artifact/studies/adaptation) |
| How well do the records represent access to care? | [NHIS analysis](https://github.com/ziwang11112/evidence-guided-virtual-cohorts-2026/tree/kdd-artifact/studies/nhis) |

The [replication guide](https://github.com/ziwang11112/evidence-guided-virtual-cohorts-2026/blob/kdd-artifact/docs/replication.md) distinguishes the executable example from aggregate replays. No model key or participant records are needed. [Fixed replication snapshot](https://github.com/ziwang11112/evidence-guided-virtual-cohorts-2026/tree/4adb875f80f61f34e1e74b9be0aa7568d15c9698).

---

<details>
<summary>Development archive · previous manuscripts and experiments through v0.55</summary>


**Same Evidence, Different Estimates: How Modeling Choices Shape Analyses of Agent-Generated Biomedical Data**

KDD Research working manuscript v0.55 · 25 November 2026

The method produces a scientific sampling program from published evidence, then tests a pairing assumption by asking the agent for another source-compatible program that changes the requested analysis. Section 2 specifies the source semantics, authored choices, execution interface and independently recomputed decision rule. Figures 2–3 show the whole-record system and the paired-column test. Algorithm 1 describes the implemented method.

[Read v0.55](biomedical_research/virtual_cohort_system/manuscript/kdd_draft_v55_2026-11-25/paper.pdf) · [Method and implementation guide](biomedical_research/virtual_cohort_system/manuscript/kdd_draft_v55_2026-11-25/README.md) · [Overleaf source](biomedical_research/virtual_cohort_system/manuscript/kdd_draft_v55_2026-11-25/overleaf_v55.zip) · [Overall system](biomedical_research/virtual_cohort_system/manuscript/kdd_draft_v55_2026-11-25/figures/evidence-to-analysis-system.drawio.png) · [Pairing mechanism](biomedical_research/virtual_cohort_system/manuscript/kdd_draft_v55_2026-11-25/figures/analysis-conditioned-generation.drawio.png)

## Archived v0.54 manuscript

KDD Research working manuscript v0.54 · 25 November 2026

What does a publication tell us about a new analysis, and what does the agent decide when it constructs individual records? The paper tests this by having an agent produce another model that satisfies the same evidence and changes the estimate. In the Australian BMI study, two programs reproduced exactly the same counts above and below the obesity cutoff at each seed, but estimated substantial BMI underreporting at 5.70% and 7.48%. The measured estimate was 4 of 90 (4.44%).

[Read v0.54](biomedical_research/virtual_cohort_system/manuscript/kdd_draft_v54_2026-11-25/paper.pdf) · [Editable Overleaf source](biomedical_research/virtual_cohort_system/manuscript/kdd_draft_v54_2026-11-25/overleaf_v54.zip) · [Australian BMI experiment and model code](biomedical_research/virtual_cohort_system/work/evidence_choice_apss_2026-11-25/RESULTS.md) · [Reviewer guide](REVIEW_GUIDE.md)

## Archived v0.52 manuscript

KDD Research working manuscript v0.52 · 25 November 2026

An agent reads published biomedical findings, chooses a joint model and writes a program that samples individual records. We study how much a scientific conclusion can change when two such programs agree with the same published evidence. In the opening example, the same cholesterol measurements can be paired to give screening rates of 9.80% and 26.17%. Both pairings have the same mean non-HDL cholesterol and reproduce the published mean individual cholesterol ratio. Measured samples provide a separate test of which analyses carry over in practice.

[Read the paper](biomedical_research/virtual_cohort_system/manuscript/kdd_draft_v52_2026-11-25/external_review.pdf) · [Figure and source guide](biomedical_research/virtual_cohort_system/manuscript/kdd_draft_v52_2026-11-25/README.md) · [Reviewer guide](REVIEW_GUIDE.md) · [Anonymous PDF](biomedical_research/virtual_cohort_system/manuscript/kdd_draft_v52_2026-11-25/paper.pdf) · [Editable source for Overleaf](biomedical_research/virtual_cohort_system/manuscript/kdd_draft_v52_2026-11-25/overleaf_v52.zip)

## Archived v0.51 manuscript

**Which Scientific Analyses Can Agent-Generated Biomedical Cohorts Support?** KDD Research working manuscript v0.51, 23 November 2026.

A scientific Agent reads published studies, selects a joint model and writes a sampling program. We run the same requested scientific analyses on virtual and measured cohorts to determine which conclusions the generated data support.

[PDF for external review](biomedical_research/virtual_cohort_system/manuscript/kdd_draft_v51_2026-11-23/external_review.pdf) · [Reviewer guide](REVIEW_GUIDE.md) · [Anonymous manuscript](biomedical_research/virtual_cohort_system/manuscript/kdd_draft_v51_2026-11-23/paper.pdf) · [Download anonymous Overleaf package](biomedical_research/virtual_cohort_system/manuscript/kdd_draft_v51_2026-11-23/overleaf_v51.zip) · [Download external-review Overleaf package](biomedical_research/virtual_cohort_system/manuscript/kdd_draft_v51_2026-11-23/overleaf_external_review_v51.zip) · [Full experiment index](biomedical_research/virtual_cohort_system/PUBLIC_RESEARCH_INDEX.md)

In a study chosen by the agent from two screened publications, 151 of 2,758 eligible Malaysian adults (5.475%) underreported BMI by more than 2 kg/m². Five of six assigned GPT sessions met the prespecified margin for the mean BMI difference. Zero of six met the margin for large underreports. The five sessions that delivered models predicted 13.06–17.06% across their primary seed medians. [Paired BMI validation](biomedical_research/virtual_cohort_system/work/autonomous_paired_validation_2026-11-23/RESULTS.md) · [Result figure](biomedical_research/virtual_cohort_system/work/autonomous_paired_validation_2026-11-23/FIGURE.pdf)

## Archived v0.50 manuscript

[v0.50 release and editable source](biomedical_research/virtual_cohort_system/manuscript/kdd_draft_v50_2026-11-22/README.md)

The three full-article experiments used 36 assigned starts. An ordinary second model and a targeted search changed the intended analysis in 0/12 vs 11/12 lipid blocks, 6/12 vs 11/12 lung blocks, and 12/12 vs 12/12 iron blocks. A conventional numerical solver given the extracted lung constraints also exhibited two admissible screening estimates, 1.18% and 52.46%. [Method contribution and reviewer questions](biomedical_research/virtual_cohort_system/manuscript/kdd_draft_v50_2026-11-22/REVIEWER_QUESTIONS.md) · [Numerical control](biomedical_research/virtual_cohort_system/work/lung_pairing_numerical_control_2026-11-22/RESULTS.md)

Figure 1 on page 2 traces a published iron-status table through three programs written by the same GPT in separate sessions. Table 1 specifies which choices the study fixes in whole-cohort construction and in an experiment that isolates pairing. [Figure and source guide](biomedical_research/virtual_cohort_system/manuscript/kdd_draft_v50_2026-11-22/README.md) · [Editable method figure](biomedical_research/virtual_cohort_system/manuscript/kdd_draft_v50_2026-11-22/figures/agent-model-authorship.drawio) · [Archived agent programs and source audit](biomedical_research/virtual_cohort_system/work/original_paper_capability_2026-11-17/SOURCE_MODEL_AUDIT.md)

Six scientific domains span 13 study families in ten countries. In the lung-function comparison, supplying evidence about paired volumes improved the estimated fraction below 0.70 in both the US and rural Malawi. It increased the error on the average individual ratio. A statistical model given the same paper predicted nearly the same results as the full-evidence agents. [Figure, protocol and independent checks](biomedical_research/virtual_cohort_system/work/spirometry_pairing_2026-11-21/RESULTS.md) · [Case and session inventory](biomedical_research/virtual_cohort_system/work/spirometry_pairing_2026-11-21/COVERAGE.json) · [Closest methods and primary sources](biomedical_research/virtual_cohort_system/manuscript/kdd_draft_v50_2026-11-22/RELATED_WORK.md)

Figure 2 compares ordinary and targeted requests for a second valid model across three original articles. Figure 3 repeats nine Kenyan lifestyle contrasts on virtual and measured participants. Figure 4 examines the effect of pairing in iron status and lifestyle. Figure 5 evaluates frozen handgrip estimates in measured populations. [Paper and figure guide](biomedical_research/virtual_cohort_system/manuscript/kdd_draft_v50_2026-11-22/README.md) · [Data substitution and all nine effects](biomedical_research/virtual_cohort_system/work/kdd_v45_build_2026-11-21/ANALYSIS_REPLAY.md) · [Community holdout](biomedical_research/virtual_cohort_system/work/chns_iron_conditional_holdout_2026-11-19/RESULTS.md)

[Repository guide as of 9 November 2026](https://github.com/ziwang11112/evidence-guided-virtual-cohorts-2026/blob/9b8920d87c3ad4cfda9e05da91e40d4570b4ae34/README.md)

[Original-paper iron experiment and measured survey](biomedical_research/virtual_cohort_system/work/original_paper_iron_sensitivity_2026-11-19/RESULTS.md) · [Checks before opening the reference](biomedical_research/virtual_cohort_system/work/original_paper_iron_sensitivity_2026-11-19/SCIENTIFIC_RESULTS.json)

## Earlier releases

[21 November v0.49 on agent model authorship](biomedical_research/virtual_cohort_system/manuscript/kdd_draft_v49_2026-11-21/README.md)


[21 November v0.48 with prospective lung-function comparisons](biomedical_research/virtual_cohort_system/manuscript/kdd_draft_v48_2026-11-21/README.md)

[21 November v0.47 with handgrip subgroup estimates](biomedical_research/virtual_cohort_system/manuscript/kdd_draft_v47_2026-11-21/README.md)

[21 November v0.46 with the clinical literature comparison](biomedical_research/virtual_cohort_system/manuscript/kdd_draft_v46_2026-11-21/README.md)

[21 November v0.45 with the frozen Kenyan reanalysis and CHNS holdout](biomedical_research/virtual_cohort_system/manuscript/kdd_draft_v45_2026-11-21/README.md)

[21 November v0.44 with bilateral grip in three recruitment settings](biomedical_research/virtual_cohort_system/manuscript/kdd_draft_v44_2026-11-21/README.md)

[21 November manuscript v0.43, with the two US lipid periods](biomedical_research/virtual_cohort_system/manuscript/kdd_draft_v43_2026-11-21/README.md)

[21 November manuscript v0.42, with the Virginia prioritization study](biomedical_research/virtual_cohort_system/manuscript/kdd_draft_v42_2026-11-21/README.md) · [20 November manuscript v0.41, with the pairing experiments](biomedical_research/virtual_cohort_system/manuscript/kdd_draft_v41_2026-11-20/README.md)

[20 November manuscript v0.40, with the first external lipid comparison](biomedical_research/virtual_cohort_system/manuscript/kdd_draft_v40_2026-11-20/README.md)

[20 November manuscript v0.39, with the prospective Nigerian iron comparison](biomedical_research/virtual_cohort_system/manuscript/kdd_draft_v39_2026-11-20/README.md)

[19 November manuscript v0.38](biomedical_research/virtual_cohort_system/manuscript/kdd_draft_v38_2026-11-19/README.md)

**New paired blood-pressure validation, 9 November 2026.** Five fresh authors generated fifteen complete 3,000-row cohorts without target individual inputs, then all were sealed before comparison with 8,352 eligible PNS records. BMI–SBP effects were 3.081–4.276 versus 3.524 mmHg per5kg/m²; BMI–DBP effects were higher than the reference (2.886–3.691 versus2.260), and residual BP correlations lower (0.466–0.646 versus0.717). All outcomes and dispersion diagnostics remain visible. Independent selection and numerical recomputation passed; no post-reveal regeneration occurred. This is a new prespecified task in an already used PNS family, not a new cohort. All authors retained their initial construction; no feedback-benefit claim is added. [All results](biomedical_research/virtual_cohort_system/reports/next_case_validation_2026-11-09/RESULTS.md) · [Figure](biomedical_research/virtual_cohort_system/reports/next_case_validation_2026-11-09/figures/pns_bp_analysis_utility.png) · [Independent recomputation](biomedical_research/virtual_cohort_system/reports/next_case_validation_2026-11-09/INDEPENDENT_RESULTS_REVIEW.md) · [Manuscript insert](biomedical_research/virtual_cohort_system/reports/next_case_validation_2026-11-09/MANUSCRIPT_INSERT.md). The existing v0.27 PDF is preserved; the new result is prepared as a separate insert.

**Methods paper v0.27, 9 November 2026.** [Read the PDF](biomedical_research/virtual_cohort_system/manuscript/methods_draft_v27_2026-11-09/paper.pdf) · [Manuscript and supplement](biomedical_research/virtual_cohort_system/manuscript/DRAFT_v0_27.md) · [Overleaf project](biomedical_research/virtual_cohort_system/manuscript/methods_draft_v27_2026-11-09/overleaf_v27.zip) · [Build QA](biomedical_research/virtual_cohort_system/manuscript/methods_draft_v27_2026-11-09/BUILD_QA.json) · [Independent editorial review](biomedical_research/virtual_cohort_system/reports/manuscript_revision_v27_2026-11-09/INDEPENDENT_REVIEW.md).

The paper studies how a scientific Agent within a host-reviewed workflow converts incomplete biomedical evidence and a research request into a joint model and analyzable records. v0.27 clarifies reviewer roles, reference populations, agreement versus inferential adequacy, and the limits of authoring-session reproduction. The PDF has 16 main pages and 42 pages overall. All 11 prior figures and 11 existing table blocks are preserved; four new tables document method, use, reference and reproduction conditions. No new clinical experiment was conducted for this revision. The independent review passed its editorial and claim-scope remit; this is not a publication-readiness judgment. [Revision response](biomedical_research/virtual_cohort_system/reports/manuscript_revision_v27_2026-11-09/REVIEW_RESPONSE.md) · [Preservation checks](biomedical_research/virtual_cohort_system/reports/manuscript_revision_v27_2026-11-09/EDITORIAL_SCOPE_QA.json) · [Reproducibility guide](biomedical_research/virtual_cohort_system/reports/manuscript_revision_v27_2026-11-09/REPRODUCIBILITY_GUIDE.md).

The [v0.26 manuscript](biomedical_research/virtual_cohort_system/manuscript/DRAFT_v0_26.md), [PDF](biomedical_research/virtual_cohort_system/manuscript/methods_draft_v26_2026-11-09/paper.pdf) and [Overleaf project](biomedical_research/virtual_cohort_system/manuscript/methods_draft_v26_2026-11-09/overleaf_v26.zip) remain in the [manuscript history](biomedical_research/virtual_cohort_system/manuscript/README.md). The [full-record strengths synthesis](biomedical_research/virtual_cohort_system/reports/strengths_synthesis_2026-11-09/RESULTS_AND_FOCUS.md) and [implementation coverage](biomedical_research/virtual_cohort_system/reports/manuscript_focus_v26_2026-11-09/METHOD_COVERAGE.md) retain each result's scope; historical controller variants are not pooled as one current release.

**Scientific-use development, 9 November 2026.** The [completed coherence experiment](biomedical_research/virtual_cohort_system/reports/analysis_use_rubric_v2_2026-11-09/RESULTS.md) evaluated an unchanged baseline and an Agent-selected repair across six tables. Violations fell from 16/9,000 to zero, while the repair introduced 16 equality-boundary values. All 156 scientific and diagnostic calculations were independently reproduced; conditional evidence gaps remain. This is a controlled development result, not new clinical validation or an overall quality claim.

## From Published Evidence to Analyzable Biomedical Cohorts with Scientific Agents

The scientific agent turns published evidence and a study request into a probability model and sampling program. The host coordinates the evidence and review budget, a numerical worker generates the records, and a separate evaluator compares the requested analyses with a measured reference.

**Executed adaptive loop, 9 November 2026.** The new [controller](biomedical_research/virtual_cohort_system/docs/ADAPTIVE_SESSION_V1.md) dispatches Agent-selected retrieval, construction, isolated execution, checks and revision. In one [existing-case run](biomedical_research/virtual_cohort_system/reports/adaptive_case_loop_2026-11-09/RESULTS.md), a fresh Agent completed 28 actions and six generated tables across a primary and a dependence-sensitivity model. All requested analyses were computed and independently reproduced. The author retained its primary model before reference evaluation; source-transfer uncertainty remains, and this run does not demonstrate an overall quality gain from revision. Full-text sources and individual tables stay local.

**Expanded methods draft v0.25, 8 November 2026.** [Read the paper (PDF)](biomedical_research/virtual_cohort_system/manuscript/methods_draft_v25_2026-11-08/paper.pdf) · [Read the manuscript and supplement](biomedical_research/virtual_cohort_system/manuscript/DRAFT_v0_25.md) · [Open the Overleaf project](biomedical_research/virtual_cohort_system/manuscript/methods_draft_v25_2026-11-08/overleaf_v25.zip).

This revision completes the statistical comparator results, makes dispersion and complete-case limitations explicit, and adds verified related work. A separate [controlled diagnostic](biomedical_research/virtual_cohort_system/reports/review_revision_2026-11-08/controlled_joint_moments/RESULTS.md) found that ordinary agents already recovered the joint law from compatible summaries; an additional consistency instruction showed no gain. Its twelve artificial deliveries are six unique tables, not new biomedical cohorts.

**Existing-case diagnosis, 8 November.** The [scientific-use report](biomedical_research/virtual_cohort_system/reports/analysis_use_diagnosis_2026-11-08/READOUT.md) and [24-analysis map](biomedical_research/virtual_cohort_system/reports/analysis_use_diagnosis_2026-11-08/USE_MAP.csv) distinguish usable reconstructions and partial external agreement from unvalidated uses. Independent mathematical checks separate historical software defects from current evidence and modeling gaps. Using all eight available age profiles does not provide a simple dispersion repair. This unit generated no new clinical tables; it guides specific evidence needs rather than retuning disclosed targets.

| What would you like to inspect? | Where to look |
| --- | --- |
| How does the system run? | Figure 1 maps the [agent action and feedback loop](biomedical_research/virtual_cohort_system/manuscript/paper_figures_v24_2026-11-06/fig1-agent-loop.drawio.svg), showing the author, executable program, source checks, retain-or-revise choice and sealed tables. The Methods follow an actual source-only revision and a retained law. [Editable architecture](biomedical_research/virtual_cohort_system/manuscript/paper_figures_v24_2026-11-06/fig1-agent-loop.drawio) · [Implementation references](biomedical_research/virtual_cohort_system/manuscript/paper_figures_v24_2026-11-06/README.md). |
| Who performs each stage, and what can be reproduced? | Table 1 names the operational actors; S17/Table S10 distinguishes study-specific review gates and model-metadata gaps. The [reproducibility guide](biomedical_research/virtual_cohort_system/reports/manuscript_revision_v27_2026-11-09/REPRODUCIBILITY_GUIDE.md) separates aggregate plotting, frozen-program replay and original Agent-session reconstruction. |
| What does a researcher receive? | Figure 2 illustrates an [iron-status request](biomedical_research/virtual_cohort_system/manuscript/paper_figures_v20_2026-11-06/fig1-agent-method.drawio.svg). A synthetic participant has a row containing both hemoglobin and ferritin. Several analyses use these same pairs. |
| What can the generated data analyze? | Figure 3 shows [all six core-replication analyses](biomedical_research/virtual_cohort_system/manuscript/paper_figures_v26_2026-11-09/fig3-analysis-utility.svg), including every author and seed. |
| What do modeling choices change? | Figure 5 compares the two models' predictions and the measured estimates in the [sealed iron study](biomedical_research/virtual_cohort_system/reports/iron_breadth_2026-11-05/RESULTS.md). |
| When do additional published associations help? | Figure 4 compares six adjusted regressions in the [glycemia evidence contrast](biomedical_research/virtual_cohort_system/reports/main_study_freeze_2026-11-03/RESULTS.md). Supplement S11 describes the regression calculation chosen by one constructor. |
| Which results extend to other requests? | Figure 6 reports the [glycemia and lipid tests](biomedical_research/virtual_cohort_system/reports/evidence_use_cross_task_2026-11-05/RESULTS.md). Figure S4 and Table S7 report the earlier prospective wave and its stopping rule. |

[Manuscript history](biomedical_research/virtual_cohort_system/manuscript/README.md) · [Sampling worker](biomedical_research/virtual_cohort_system/cohort_harness/execution.py) · [Declared-statistic checks](biomedical_research/virtual_cohort_system/cohort_harness/semantic_feedback_v1.py) · [Current research focus](biomedical_research/virtual_cohort_system/docs/CURRENT_RESEARCH_FOCUS.md) · [Lipid pair diagnostic](biomedical_research/virtual_cohort_system/manuscript/Q5_LIPID_ORDER_POST_HOC_v19.md) · [Archived v0.18 review guide](https://github.com/ziwang11112/evidence-guided-virtual-cohorts-2026/blob/ec07b03ea20745f731a4cd347d44808e9b803686/REVIEW_GUIDE.md) · [Dataset exposure registry](biomedical_research/virtual_cohort_system/docs/DATASET_EXPOSURE_REGISTRY.md).


</details>
