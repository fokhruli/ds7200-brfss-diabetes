# Preprocessing, cleaning and EDA for 2021–2025

This folder repeats the data part of the pipeline (download, cleaning, EDA) with **2025 added**. It doesn't change anything in
`notebooks/`, `results/` or `figures/`. On Rivanna it also leaves the original pipeline's data alone: everything goes under
`DATA_DIR/v2021_2025/`. The CDC zips that the original notebook 00 downloaded are only read from there.

## Notebooks (run in order)

| Notebook | Task | Replaces (2021–2024 version) |
|---|---|---|
| `notebooks/01_data_download_and_convert.ipynb` | reuse or download the CDC zips for 2021–2025, common schema, Parquet; states per year | `notebooks/00_…` |
| `notebooks/02_data_cleaning_and_preprocessing.ipynb` | answer-code checks per year, label, recoding, BMI outliers, features, consistency checks, missing values | `notebooks/01_…` |
| `notebooks/03_exploratory_data_analysis.ipynb` | EDA: demographics, prevalence (weighted, 95% CI), risk factors (box, stacked, Cramér's V, PCA), outcomes by group, 2025 drift | `notebooks/03_…` |

Each notebook writes its small outputs to `results/` and `figures/` **in this folder**.
`assets/us_states_albers.json` holds the US state outlines for the state map (Census cartographic boundaries, public domain,
Albers projection); `assets/make_us_states.py` rebuilds it.

## Data

| | |
|---|---|
| Years | 2021–2025 |
| 2025 | Released by CDC in August 2026, 356,158 respondents. **California, Mississippi, Nevada and the US Virgin Islands are not in the public file** because they missed CDC's minimum requirements. Other years miss a few states as well (2021: Florida; 2023: Kentucky, Pennsylvania; 2024: Tennessee), so 46 of 54 states and territories are in all five years |
| Paths | `DATA_DIR/v2021_2025/{raw,parquet,clean}`; `DATA_DIR` defaults to `/standard/ds7200-apt4c/team_brfss_diabetes/brfss` (or set `BRFSS_DATA_DIR`) |

All CDC variable names used by the project exist in the 2025 file under the same names as in 2024. Notebook 02 also checks the
answer codes year by year.

## What changed compared with the original notebooks

1. **2025 added.** Blood pressure and cholesterol are asked in odd years, so `INCLUDE_BP_CHOL = True` now keeps three years
   (2021, 2023, 2025) instead of two.
2. **Row filters F0–F4** (settings in the *Configuration* cell of 02; funnel in `results/preprocessing_row_counts.csv`):

   | Filter | Rule | Rows removed |
   |---|---|---|
   | F0 | years 2021–2025, no blood pressure / cholesterol | 0 |
   | F1 | drop invalid diabetes answers (don't know, refused, blank) | 4,872 |
   | F2 | drop diabetes **only during pregnancy** (the original labeled it 0) | 16,963 |
   | F3 | keep the **50 states + DC** (drop Puerto Rico, Guam, US Virgin Islands) | 37,328 |
   | F4 | drop near-empty records: 10 or more of the 20 model features missing | 293 |
   | | **2,130,976 raw → 2,071,520 clean (97.2%)** | |

   Pre-diabetes stays labeled 0, and respondents with a few missing answers stay in the data.
3. **Answer codes checked per year** (`results/unexpected_codes.csv`, `results/code_share_shifts.csv`). This catches a
   renamed CDC variable whose codes changed.
4. **BMI outliers capped at fixed bounds of 12–70** (`BMI_CAP = "fixed"`) instead of the 0.5th/99.5th percentiles (about
   17–53). The bounds don't come from the data, so they can't leak information from the test set. Real class III obesity
   (BMI 53–70, the group with the highest diabetes rate) is no longer capped. The old rule is still available as
   `BMI_CAP = "quantile"`.
5. **`state_in_all_years`**, a new extra column (not a model feature). It is 1 for states with respondents in every year.
   Trends across years in 03 use these 44 states (counting DC) only, so states that are missing in some years don't distort the trend.
6. **Consistency checks** (`results/consistency_checks.csv`): `has_insurance` vs `insurance_type`, and `bmi_category` vs BMI.
7. **Missing values by year** (`results/missing_share_by_year.csv`).

The **model features are unchanged** (17 categorical + 3 numeric, see `results/feature_spec.json`).

## Results of the cleaning run (notebook 02)

| | |
|---|---|
| Rows | 2,130,976 raw → 2,071,520 clean (289,225 with diabetes, 14.0% of the sample) |
| Diabetes rate by year (survey-weighted, 44 states in every year) | 11.2% (2021), 12.1%, 12.0%, 12.5%, 12.4% (2025) |
| Code checks | no unexpected codes in any year; 2 share shifts, both explained in notebook 02 (not code changes) |
| Consistency | 1 + 1 rows with conflicting insurance answers; `bmi_category` always matches BMI |
| BMI | 1,127 values capped at 70 (the old percentile rule would cap about 18,600 values at 16.9 / 53.6) |

The EDA (notebook 03) runs on this clean table. Its parts: A Demographic Information, B Diabetes Prevalence, C Risk Factors,
D Health Outcomes by Group, E Data Quality, F Summary. Population rates are survey-weighted with design-based 95% CIs, which use
the `strata` (`_STSTR`) and `psu` (`_PSU`) columns added to the clean table.

## Missing values: current handling and a recommendation

**Current handling.** Nothing is imputed with a value learned from the data before the train/test split:

| Features | Cleaning (notebook 02 here) | Modeling (original `04`–`06`, `feature_stages()`) |
|---|---|---|
| 17 categorical | don't know / refused / blank → its own level, `missing` | `StringIndexer(handleInvalid="keep")`, used as is |
| 3 numeric (`bmi`, `physical_bad_days`, `mental_bad_days`) | left as null | `Imputer(strategy="median")`, fitted on the training folds only |

**Why it matters.** Missing answers aren't random, and for the numeric features the median imputation hides that
(clean table, 2021–2025):

| Feature | Missing | Diabetes rate, missing | Diabetes rate, answered |
|---|---|---|---|
| `physical_bad_days` | 2.4% | **21.1%** | 13.8% |
| `bmi` | 9.9% | 13.0% | 14.1% |
| `heavy_drinker` (categorical) | 9.1% | 12.4% | 14.1% |
| `income` (categorical) | 20.4% | 13.8% | 14.0% |

- The median of `physical_bad_days` is **0**, so respondents who skipped the question, the group with the highest diabetes
  rate, are imputed as having no bad days, the healthiest value.
- 69% of respondents with a missing BMI are women (52.5% of all respondents): BMI is missing more often for women, not at random.
- The categorical features don't have this problem: the `missing` level lets the models learn from not answering.

**Recommendation for the model notebooks.** Keep the median imputation, and add a 0/1 missing indicator for each numeric
feature, so the models can tell an imputed value from a real one:

```python
df = (df.withColumn("bmi_missing", F.col("bmi").isNull().cast("double"))
        .withColumn("physical_days_missing", F.col("physical_bad_days").isNull().cast("double"))
        .withColumn("mental_days_missing", F.col("mental_bad_days").isNull().cast("double")))
```

- **Option A:** add these columns in notebook 02 and list them under `numeric` in `feature_spec.json`. They have no nulls, so
  `Imputer` leaves them unchanged and `04`–`06` need no code change. The rule learns nothing from the data, so it doesn't leak.
- **Option B:** add a `SQLTransformer` stage before `Imputer` in `feature_stages()` and pass the three columns to the
  `VectorAssembler`. Same result, but it changes the shared helper in `04`–`06`.

Either way the models go from 20 to 23 features. More complex imputation (MICE, k-nearest neighbors) isn't worth it here:
Spark MLlib doesn't provide it, it is costly on 2 million rows, and a `missing` level is the usual treatment for survey answers.

**For EDA:** plot only the answered values and report missing shares separately. Median-imputed data would show a false spike
at the median (e.g. BMI 27.4).

## Using it with the original model notebooks

The clean table has the same columns as the original one, plus `state_in_all_years`. To train on 2021–2025, set `CLEAN_PATH` in
the setup cell of the original `02`–`08` to `f"{DATA_DIR}/v2021_2025/clean/brfss_clean.parquet"`. Change their
`TRAIN_PATH` / `TEST_PATH` / `MODEL_DIR` / `PRED_DIR` too, so the 2021–2024 outputs aren't overwritten. Run those notebooks
on a branch, because they are owned by other team members.

## How to run

On Rivanna: use the same JupyterLab session and kernel as the original notebooks, then run 01 → 02 → 03.
Elsewhere: `pip install -r ../requirements.txt`, set `BRFSS_DATA_DIR` to a local folder, and set `SPARK_DRIVER_MEMORY`
(e.g. `8g`) if the machine has less than 32 GB of memory.
