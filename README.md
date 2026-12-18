# SorSU - CICT Desktop Data Analytics Application

Desktop data analytics application built with **PySide6**, **pandas**, **scikit-learn**, and **matplotlib** for importing CSV files, inspecting schemas, preparing features, creating exploratory charts, and running regression, classification, and clustering workflows.

## Setup & Run (Windows / PowerShell)

~~~~powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python app.py
~~~~

On macOS/Linux, activate the virtual environment with `source .venv/bin/activate`.

## Project Structure

- `app.py` — main desktop entry point and GUI workflow
- `requirements.txt` — Python dependencies
- `assets/` — approved logo files named `SorSU_Logo` and `CICT_Logo` (`.png`, `.jfif`, `.jpg`, or `.jpeg`)
- `data/` — sample CSV datasets for testing and demonstration
- `docs/` — technical report PDF (2–4 pages) and manual reference

## Sample Datasets

| Dataset | Task | Target | Expected Feature Types |
| --- | --- | --- | --- |
| `data/regression_example.csv` | Regression | Continuous numeric target | Numeric predictors (plus categorical/datetime columns supported by the pipeline) |
| `data/classification_example.csv` | Classification | Categorical class target | Numeric and/or categorical predictors |
| `data/clustering_example.csv` | Clustering | None (unsupervised) | Numeric features for `k`-cluster grouping and 2D/PCA visualization |

## Core Capabilities

- **Import & Inspect:** Row/column counts, inferred types (`Numeric`, `Datetime`, `Categorical / Text`), missing-value summaries, unique counts, 50-row preview, and error banners for invalid/empty files.
- **Prepare & Engineer:** Deduplication, targeted missing-value drops, date-part extraction, safe ratios, `log1p` transforms on non-negative numeric columns, change logging, and train/test splitting before fitting supervised preprocessors to avoid data leakage.
- **Explore:** Histogram (numeric), bar chart (category counts), and scatter plot (numeric X vs. Y with optional legend grouping), updated dynamically with Light/Dark theme support.
- **Modeling:** Regression (MAE, R², Actual vs. Predicted plot, residuals table), classification (accuracy, confusion matrix, small-class/split warnings), and clustering (cluster counts, silhouette score when defined, 2D/PCA plot).

## Documentation & Notes

- **In-App Manual:** Accessible from the application interface (and kept aligned with the manual copy).
- **Technical Report:** Included as a 2–4 page PDF covering workflow, algorithms, preprocessing/leakage checks, validation, screenshots, limitations, and AI-use disclosure.
- **Caveats:** Identifier and target columns are restricted from invalid predictor selections; results reflect patterns in the uploaded CSV and do not imply causation.