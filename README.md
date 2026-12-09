# Predicting Diabetes from Behavioral Risk Factors with PySpark

**DS 7200 Distributed Computing: Final Project (Fall 2026)**
Team: Fokhrul Islam · Jeffrey Zhang · Ziqian Zhang

## Purpose

An end-to-end, distributed PySpark pipeline on the CDC Behavioral Risk Factor Surveillance System (BRFSS) that:

1. **Describes** how diabetes, obesity, insurance coverage and mental health vary across age, income and other population groups.
2. **Predicts** whether a respondent reports a diabetes diagnosis from demographic, behavioral and access-to-care variables
   (benchmark logistic regression vs. elastic-net logistic regression vs. random forest vs. gradient-boosted trees).
3. **Measures** how Spark design choices (file format, caching, partitioning, data size, cores) affect runtime.

## Data

| | |
|---|---|
| Source | [CDC BRFSS annual survey data](https://www.cdc.gov/brfss/annual_data/annual_data.htm) (SAS transport `.XPT` files + codebooks) |
| Years | 2021–2024 (about 450k respondents per year, about 1.8M rows in total); 2025 is also available |
| Unit | one survey respondent |
| Target | `DIABETE4` → `label` (1 = told they have diabetes, 0 = no / pre-diabetes) |
| Storage | **Not in git.** Raw and processed data live in the shared Rivanna folder set by `DATA_DIR` (default `/standard/ds7200-apt4c/team_brfss_diabetes/brfss`) |

Variable names change between years (e.g. insurance is `_HLTHPL1` in 2023 and `_HLTHPL2` in 2024), and some questions are only
asked in odd years (blood pressure, cholesterol). `00_data_download_and_convert.ipynb` maps every year to one common schema.

## Pipeline

```
CDC .XPT per year ──pandas, chunked──▶ Parquet (partitioned by year)
      ──Spark──▶ clean + engineered features ──▶ stratified train/test split
      ──Spark ML Pipelines + CrossValidator──▶ LR / RF / GBT ──▶ evaluation, champion, sensitivity
      └─ timing experiments on the same data (format, caching, partitions, size, cores)
```

## Repository layout

```
ds7200-brfss-diabetes/
├── README.md
├── requirements.txt
├── .gitignore
├── docs/PLAN.md        # schedule, roles, open decisions, rubric checklist
├── notebooks/          # run in order 00 -> 08
├── results/            # small CSV/JSON outputs (committed)
├── figures/            # plots for slides and paper (committed)
├── slides/             # presentation outline + final deck
└── paper/              # paper outline + final PDF
```

## Notebooks

| Notebook | Task | Rubric section | Suggested owner |
|---|---|---|---|
| `00_data_download_and_convert.ipynb` | download CDC files, common schema, Parquet | Data import | Fokhrul |
| `01_data_import_and_preprocessing.ipynb` | label, recoding, binning, outliers, missing values | Preprocessing (2 pts) | Ziqian |
| `02_train_test_split.ipynb` | stratified 80/20 split, class weights, dev sample | Splitting (1 pt) | Ziqian |
| `03_exploratory_data_analysis.ipynb` | weighted prevalence plots, correlations | EDA, ≥ 2 graphs (2 pts) | Ziqian |
| `04_model_benchmark_logistic_regression.ipynb` | benchmark LR + elastic-net LR with CV | Models (3 pts) | Jeffrey |
| `05_model_random_forest.ipynb` | random forest with CV, feature importances | Models | Jeffrey |
| `06_model_gradient_boosted_trees.ipynb` | GBT with CV, feature importances | Models | Jeffrey |
| `07_model_evaluation_and_comparison.ipynb` | metrics, comparison, champion, sensitivity | Evaluation (2 pts) | Jeffrey |
| `08_spark_performance_experiments.ipynb` | format, caching, partitions, size, cores | Spark / scalability | Fokhrul |

Each notebook starts with a description cell (purpose, inputs, outputs), as the instructions require.

## How to run (Rivanna)

1. Open **JupyterLab** through Open OnDemand with the class allocation. Request at least 8 cores and 32 GB for full runs
   (less is fine while developing).
2. Pick the **DS7200 Spark 4.2.0** kernel. If it's missing, run `bash /standard/ds7200-apt4c/setup.sh` once in a terminal.
3. Create the shared data folder once: `mkdir -p /standard/ds7200-apt4c/team_brfss_diabetes/brfss`, and make sure all three of us
   can read and write it. To use another location, edit `DATA_DIR` in the setup cell or set `BRFSS_DATA_DIR`.
4. Run the notebooks in order (`00` → `08`). Each one reads the previous one's outputs from `DATA_DIR`.

Tips:
- Build models with `DEV_MODE = True` (10% training sample) in `04`–`06`, then switch to `False` for the final results
  and re-run `07`. Notebook 07 warns if the models were trained on different data.
- `08` has a `QUICK_TEST` switch to check that it runs in a few minutes. Report timings only from a full run
  (`QUICK_TEST = False`), and fill in `NODE_NOTE` with the cores and memory of your session.
- Check the first line printed by the setup cell: `parallelism` should equal the number of cores you requested.
  The login nodes allow 1 core per user, so run Spark in an Open OnDemand session, not on a login node.

## Working together on GitHub

- **One owner per notebook.** Notebooks merge badly, so ask before editing someone else's.
- **Branch per task** (`eda`, `models`, `perf`, …) → Pull Request → a teammate reviews → merge into `main`.
- `git pull` before every work session.
- **Never commit data.** `.gitignore` blocks Parquet/XPT/zip files; small tables in `results/` and figures are fine.
- The contract between notebooks is the paths in the setup cell plus `results/feature_spec.json` (written by `01`).
  Announce changes to either in the group chat.

## Deadlines

| Date | Milestone |
|---|---|
| Wed Dec 2, 2026 | Presentation (recorded; every member presents a part) |
| Wed Dec 9, 2026 | Code + paper (max 6 pages); confirm on Canvas |

See [`docs/PLAN.md`](docs/PLAN.md) for the schedule, roles and checklist.

## Contributions

_To fill in (also required in the paper)._

- Fokhrul Islam: Rivanna/Spark setup, data download and Parquet conversion (00), model design and experiments (08), GitHub repository maintenance and set-up, PowerPoint editing
- Jeffrey Zhang: four models with cross-validation (04--06); evaluation, sensitivity, thresholds (07), all parts of the final paper (editing and setup), created final PowerPoint for presentation
- Ziqian Zhang: preprocessing (01), stratified split and class weights (02), weighted EDA (03), (paper initialization)

## References

- Centers for Disease Control and Prevention. *Behavioral Risk Factor Surveillance System: annual survey data and codebooks.*
- Xie Z, Nikolayeva O, Luo J, Li D. Building risk prediction models for type 2 diabetes using machine learning techniques.
  *Preventing Chronic Disease*, 2019.
- Apache Spark. *MLlib: Main Guide* (Pipelines, CrossValidator, classification).
