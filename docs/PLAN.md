# Project plan

## Schedule

| Date | Goal | Done when |
|---|---|---|
| Fri 11/27 – Sat 11/28 | Repo + data | All 3 can clone on Rivanna; data downloaded and converted to Parquet (`00`); open decisions below settled |
| Sat 11/28 – Sun 11/29 | Cleaning, split, EDA | `brfss_clean.parquet` + `feature_spec.json` (`01`); train/test written (`02`); 4–6 EDA plots (`03`) |
| Sun 11/29 – Mon 11/30 | First models + timings | All 4 models trained on the dev sample with small grids (`04`–`06`); metrics table (`07`); 1–2 performance plots (`08`) |
| **Mon 11/30 night** | **Freeze numbers for the slides** | |
| Tue 12/1 | Slides, rehearsal, recording | Every member presents their part (`slides/README.md`) |
| **Wed 12/2** | **Presentation** | |
| Thu 12/3 – Sat 12/5 | Full runs | Full CV on the full training set; sensitivity analysis; all 5 performance experiments; final figures |
| Sun 12/6 – Mon 12/7 | Paper + code cleanup | Section drafts (`paper/README.md`); README and requirements finished |
| Tue 12/8 | Final pass | Every notebook re-run top to bottom; one person edits the paper for consistency |
| **Wed 12/9** | **Submit code + paper** | Confirm the due date on Canvas |

## Roles (suggested; swap freely)

| Person | Owns | Presents |
|---|---|---|
| Fokhrul | repo, Rivanna/Spark setup, `00`, `08` | executive summary, data pipeline and Spark setup, performance results |
| Ziqian | `01`, `03` (incl. survey-weighted prevalence) | data summary, preprocessing, EDA findings |
| Jeffrey | `02`, `04`–`07` | models, performance, champion, conclusions |

Everyone writes the paper sections that match their notebooks.

## Open decisions (settle on day 1)

All three data decisions live in `01_data_import_and_preprocessing.ipynb`: years and pregnancy-only diabetes are switches in its
*Configuration* cell (`INCLUDE_BP_CHOL`, `PREGNANCY_DIABETES_AS`), and the feature list is `MODEL_CATEGORICAL` / `MODEL_NUMERIC` in step 8.
Changing one means editing a line and re-running 01.

- [ ] **Years.** 2021–2024 without blood pressure / cholesterol, or odd years only (2021, 2023) with them?
      `_RFHYPE6` / `_RFCHOL3` exist in the 2023 file but not in 2024.
- [ ] **Final feature list.** Variable names for 2021–2024 are mapped and checked in `00` (see `results/column_sources_by_year.csv`);
      decide which features to keep.
- [ ] **Pregnancy-only diabetes** (`DIABETE4 = 2`): label it 0 (default) or drop it?
- [ ] **Shared data folder** name and permissions (default `/standard/ds7200-apt4c/team_brfss_diabetes/brfss`).
- [ ] **Talk length** and recording format (Canvas).

## Rubric checklist

Code (10 pts):

- [ ] Data import and preprocessing (2): imputing, binning, filtering, outlier treatment, feature engineering (`00`, `01`)
- [ ] Data splitting (1): test set held out and never used for training or tuning (`02`)
- [ ] EDA with at least 2 graphs (2) (`03`)
- [ ] At least 3 models built with Pipelines (3): benchmark + 2 more sophisticated models (`04`–`06`)
- [ ] Model evaluation (2): accuracy, precision, recall, F1, confusion matrix, AUROC + comparison between models (`07`)
- [ ] K-fold cross-validation of hyperparameters (`04`–`06`)
- [ ] Sensitivity analysis for the champion model (`07`)
- [ ] Every notebook: description at the top, task in the filename
- [ ] `README.md` and `requirements.txt`

Presentation (10 pts): executive summary · data summary · preprocessing · models · performance · conclusions and future work.
Graded on content, organization/aesthetics and delivery.

Paper (10 pts): abstract · data and methods · results · conclusions · contributions. Max 6 pages plus appendix.
