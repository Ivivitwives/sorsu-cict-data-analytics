# SorSU - CICT Desktop Data Analytics Application Manual


## 1. Installation & Launch
1. Create a virtual environment:
   `python -m venv .venv`
2. Activate the virtual environment:
   `.\.venv\Scripts\Activate.ps1`
3. Install dependencies:
   `pip install -r requirements.txt`
4. Approved logo files may use `.png`, `.jfif`, `.jpg`, or `.jpeg`; place them in `assets/` using the existing `SorSU_Logo` or `CICT_Logo` names.
5. Run `python app.py`. Use the top-right button to switch between **Light** (default) and **Dark** themes.

## 2. Step 01 — Import & Inspect
- Click **Upload CSV File...** to choose a `.csv` file.
- The app displays row and column counts, inferred types (`Numeric`, `Datetime`, `Categorical / Text`), missing-value counts/percentages, unique counts, and a 50-row preview.
- Unreadable, empty, or non-CSV files display an error banner instead of crashing.

## 3. Step 02 — Prepare & Engineer
- Remove duplicate rows, drop rows containing missing values in selected columns, or engineer features (extracting date parts, computing safe ratios, or applying `log1p` to non-negative numeric columns).
- Every change is logged with affected counts.
- Supervised workflows split into train and test sets **before** fitting imputers, scalers, or encoders to prevent test-set data leakage. Missing values may remain for the supervised pipeline to impute within training data only.

## 4. Step 03 — Explore
- Switch between **Histogram (Numeric)**, **Bar Chart (Category Counts)**, and **Scatter Plot (Numeric X vs Y)** with optional legend grouping.
- Titles, axis labels, legends, and plain-language summaries update from the active dataset.

## 5. Steps 04–06 — Modeling
- **Regression:** Choose a numeric target, predictors, test split, and random seed; review MAE, R², the Actual vs. Predicted plot, and the test-row table. **Actual** is the observed target, **Predicted** is the model estimate, and **Residual** is Actual minus Predicted.
- **Classification:** Choose a categorical target, predictors, test split, and random seed; review accuracy, confusion matrix, and warnings on small classes or splits.
- **Clustering:** Choose features and number of clusters (`k`) without a target label; review cluster counts, silhouette score (when defined), and 2D/PCA cluster plots.

## 6. Limitations & Troubleshooting
- Identifier columns and target columns are blocked from invalid predictor selections.
- Results show patterns/associations in the uploaded data and do not prove causation; be cautious with small sample sizes or imbalanced classes.