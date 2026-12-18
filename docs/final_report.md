# Final Project Report: Desktop Data Analytics Application
**Course:** CS 212 – Introduction to Computational Science (1st Semester, AY 2026–2027)  
**Institution:** Sorsogon State University – College of Information and Communications Technology (Bulan Campus)  
**Team Members:** [Add actual member surnames before submission]  
**Date:** December 2026  

---

## 1. Workflow & Application Architecture
The application is a desktop graphical user interface (GUI) built with **Python** and **PySide6**, paired with `pandas`, `numpy`, `scikit-learn`, and `matplotlib`. It is structured so a non-programmer can complete an end-to-end data science workflow without editing source code or running notebooks:

1. **Import & Inspect (`01 Import & Inspect`):** Loads user-selected `.csv` files via a file dialog, validates file integrity/formatting, and displays row/column counts, inferred column types (`Numeric`, `Datetime`, `Categorical / Text`), missing-value counts/percentages, unique counts, and a 50-row preview.
2. **Prepare & Engineer (`02 Prepare & Engineer`):** Supports duplicate row removal, column-targeted missing-value handling, and documented feature engineering while recording every action and affected count in an audit log.
3. **Explore (`03 Explore`):** Generates dynamic histograms, category bar charts, and scatter plots (with optional legend grouping), axis labels, titles, and plain-language summaries.
4. **Supervised & Unsupervised Modeling (`04 Regression`, `05 Classification`, `06 Clustering`):** Runs task-appropriate models with role checks (excluding IDs and target leakage), repeatable random seeds, evaluation metrics, plots, and plain-language explanations.
5. **In-App Manual (`? Manual`):** Provides setup instructions, dataset expectations, workflow guides, output interpretation, and troubleshooting notes directly inside the GUI.

The top bar displays both the **SorSU** and **CICT** logos, active dataset status, and a **Light** (default) / **Dark** theme toggle.

---

## 2. Selected Algorithms & Task Suitability
* **Regression (Numeric Target):** Implemented **Ridge Regression** (regularized linear model) and **Random Forest Regressor** (ensemble of decision trees). Evaluated using a configurable train/test split, **Mean Absolute Error (MAE)**, **$R^2$**, and an **Actual vs. Predicted** scatter plot with an ideal diagonal reference line.
* **Classification (Categorical Target):** Implemented **Logistic Regression** and **Random Forest Classifier**. Evaluated using a train/test split, **Accuracy**, a **Confusion Matrix** visualization, and warnings when classes have very few examples or a split may be under-represented.
* **Clustering (Unsupervised Grouping):** Implemented **K-Means** without a target label on standardized numeric features. Displays cluster counts, **Silhouette Score** (when defined for $\ge 2$ clusters), and a 2D visualization (direct 2D coordinates or **PCA** 2D projection when $>2$ features are selected, with the projection method stated).

A single dataset does not need to fit all three tasks; the app checks column types and warns or blocks invalid selections.

---

## 3. Preprocessing, Feature Engineering & No-Leakage Validation
### Preprocessing & Feature Engineering
* **Cleaning:** Users can remove exact duplicate rows and explicitly drop rows with missing values in selected columns. Missing values may remain for supervised analysis, where numeric and categorical imputers are fit only on training data inside the modeling pipeline.
* **Engineered Features:** Implemented three documented feature-engineering options:
  1. *Date component extraction* (year, month, day of week from parsed dates),
  2. *Derived numeric ratio* ($A / B$ with zero and missing denominators safely set to `NaN`), and
  3. *Log1p transformation* ($\ln(1 + x)$ for non-negative numeric columns).

### Leak-Free Train/Test Validation
For supervised tasks (**Regression** and **Classification**), the dataset is split into training and test partitions (`train_test_split` with a user-configurable test proportion and random seed) **before** fitting imputers, scalers (`StandardScaler`), encoders (`OneHotEncoder` with `handle_unknown="ignore"`), or estimators via `Pipeline` and `ColumnTransformer`. Transformers are fit on training data only and applied to test data to prevent test-set information leakage and support repeatable runs.

---

## 4. Sample Screenshots & Results
Capture 3–5 screenshots during the final demonstration and save them in `screenshots/`: Import & Inspect, Prepare & Engineer, Explore, Regression/Classification, and Clustering. Add the observed metrics and cluster counts alongside each image before exporting the report.

The supplied CSV examples in `data/` support verification:

* `regression_example.csv`: numeric target `exam_score`, numeric predictors `study_hours`, `attendance_pct`, and `practice_tests`.
* `classification_example.csv`: categorical target `performance_band`, numeric predictors `study_hours`, `attendance_pct`, and `practice_tests`.
* `clustering_example.csv`: no target; numeric features `study_hours`, `attendance_pct`, and `practice_tests`.

Use test size `0.20` and seed `42` for repeatable supervised runs. Record the resulting MAE, R², accuracy, confusion-matrix classes, cluster counts, and silhouette score after the final dataset run.

---

## 5. Limitations & Responsible Data Use
* **No Causation from Correlation/Prediction:** Predictive accuracy or cluster grouping reflects statistical patterns in the uploaded CSV and does not establish cause-and-effect relationships.
* **Sample Size & Class Imbalance:** Small datasets or heavily imbalanced classes can yield noisy metrics, unstable splits, or under-represented test classes; the interface surfaces warnings when small classes or split issues are detected.
* **Feature & Scaling Sensitivity:** Unscaled features or noisy predictors can distort distance-based clustering (`K-Means`) or linear weights (`Ridge` / `LogisticRegression`), and ID/target columns are restricted from invalid predictor roles.
* **Data Privacy:** Only public, synthetic, or properly authorized test datasets with no personal records or credentials are used for testing and demonstration.

---

## 6. AI-Use Statement
During development of this project, team members used an AI coding assistant to help review requirements, draft starter modules (`data_manager.py`, `preprocessing.py`, `modeling.py`, PySide6 views), and improve documentation. The team reviewed, tested, and modified the generated code before submission.

* **Team Responsibilities & Verification:** Before submission, replace this line with the actual members' individual substantive contributions. Every team member must be able to explain the architecture, preprocessing, algorithms, and evaluation, and must demonstrate the code on sample and unseen CSV datasets.