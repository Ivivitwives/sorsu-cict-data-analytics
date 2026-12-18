from dataclasses import dataclass, field
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from core.data_manager import DatasetState

MAX_CLASSIFICATION_CLASSES = 15


def suitable_target_columns(df: pd.DataFrame, task: str) -> list[str]:
    if df is None or df.empty:
        return []

    suitable: list[str] = []
    numeric_classes: list[str] = []
    for column in df.columns:
        series = df[column]
        if DatasetState.is_likely_id(series) or pd.api.types.is_datetime64_any_dtype(series):
            continue
        distinct = int(series.nunique(dropna=True))
        if task == "regression":
            if pd.api.types.is_numeric_dtype(series) and distinct >= 2:
                suitable.append(str(column))
        elif task == "classification":
            if 2 <= distinct <= MAX_CLASSIFICATION_CLASSES:
                if pd.api.types.is_numeric_dtype(series):
                    numeric_classes.append(str(column))
                else:
                    suitable.append(str(column))
    if task == "classification":
        suitable.extend(numeric_classes)
    return suitable


@dataclass
class PrepState:
    working_df: pd.DataFrame | None = None
    audit_log: list[str] = field(default_factory=list)
    engineered_features: list[str] = field(default_factory=list)

    def sync_from_raw(self, raw_df: pd.DataFrame | None) -> None:
        if raw_df is None:
            self.working_df = None
            self.audit_log.clear()
            self.engineered_features.clear()
            return
        self.working_df = raw_df.copy()
        self.audit_log = [f"Initialized working copy from raw dataset ({len(raw_df):,} rows, {len(raw_df.columns)} columns)."]
        self.engineered_features.clear()

    def remove_duplicates(self) -> str:
        if self.working_df is None:
            return "No dataset loaded."
        before = len(self.working_df)
        self.working_df = self.working_df.drop_duplicates().reset_index(drop=True)
        removed = before - len(self.working_df)
        msg = f"Removed {removed:,} duplicate row(s); {len(self.working_df):,} rows remain."
        self.audit_log.append(msg)
        return msg

    def handle_missing_values(self, strategy: str, columns: list[str]) -> str:
        if self.working_df is None or not columns:
            return "Select at least one column for missing-value handling."
        df = self.working_df.copy()
        affected_cells = 0
        rows_before = len(df)

        if strategy == "Drop rows with missing in selected columns":
            mask = df[columns].isna().any(axis=1)
            affected_cells = int(df.loc[mask, columns].isna().sum().sum())
            df = df.loc[~mask].reset_index(drop=True)
            msg = (
                f"Dropped {rows_before - len(df):,} row(s) containing missing values in {columns} "
                f"({affected_cells:,} missing cell(s) cleared)."
            )
        elif strategy == "Leave missing values for supervised training pipeline":
            affected_cells = int(df[columns].isna().sum().sum())
            msg = (
                f"Kept {affected_cells:,} missing cell(s) in {columns}; supervised models will fit "
                "training-data imputers only."
            )
        else:
            return "Unsupported missing-value option."

        self.working_df = df
        self.audit_log.append(msg)
        return msg

    def add_engineered_feature(
        self,
        method: str,
        col_a: str,
        col_b: str | None = None,
        new_name: str = "",
    ) -> tuple[bool, str]:
        if self.working_df is None:
            return False, "Load a dataset first."
        df = self.working_df.copy()

        if method == "Extract Date Component (Year / Month / DayOfWeek)":
            if col_a not in df.columns:
                return False, "Select a valid date column."
            dt = pd.to_datetime(df[col_a], errors="coerce")
            if dt.notna().sum() == 0:
                return False, f"Column '{col_a}' could not be parsed as dates."
            base = new_name.strip() or col_a
            c_year = f"{base}_year"
            c_month = f"{base}_month"
            c_dow = f"{base}_dayofweek"
            df[c_year] = dt.dt.year
            df[c_month] = dt.dt.month
            df[c_dow] = dt.dt.dayofweek
            added = [c_year, c_month, c_dow]
            desc = f"Engineered date components {added} from '{col_a}'."

        elif method == "Derived Numeric Ratio (A / B, safe zero)":
            if not col_a or not col_b or col_a not in df.columns or col_b not in df.columns:
                return False, "Select both Column A and Column B."
            a = pd.to_numeric(df[col_a], errors="coerce")
            b = pd.to_numeric(df[col_b], errors="coerce")
            if a.isna().all() or b.isna().all():
                return False, "Both columns must contain numeric values for a ratio."
            out_col = new_name.strip() or f"{col_a}_per_{col_b}"
            df[out_col] = np.where((b.isna()) | (b == 0), np.nan, a / b)
            added = [out_col]
            desc = f"Engineered ratio '{out_col}' = ({col_a} / {col_b}) with zero/missing denominator guarded as NaN."

        elif method == "Log1p Transform (Non-negative Numeric)":
            if col_a not in df.columns:
                return False, "Select a numeric column."
            s = pd.to_numeric(df[col_a], errors="coerce")
            if s.isna().all():
                return False, f"Column '{col_a}' is not numeric."
            if (s.dropna() < 0).any():
                return False, f"Column '{col_a}' contains negative values; log1p requires values >= 0."
            out_col = new_name.strip() or f"{col_a}_log1p"
            df[out_col] = np.log1p(s)
            added = [out_col]
            desc = f"Engineered log1p transform '{out_col}' = log(1 + {col_a})."

        else:
            return False, "Unknown feature engineering option."

        self.working_df = df
        self.engineered_features.extend(added)
        self.audit_log.append(desc)
        return True, desc


def validate_features_and_target(
    df: pd.DataFrame,
    task: str,
    predictors: list[str],
    target: str | None = None,
) -> tuple[bool, list[str], list[str]]:
    """
    Returns (is_valid, errors, warnings).
    Excludes target or ID-like columns from predictors when inappropriate.
    """
    errors: list[str] = []
    warnings: list[str] = []

    if df is None or df.empty:
        return False, ["No dataset available."], []

    if task in ("regression", "classification"):
        if not target or target not in df.columns:
            errors.append("Select a valid target column.")
        else:
            if target in predictors:
                errors.append(f"Target column '{target}' cannot also be used as a predictor (data leakage).")
            y = df[target].dropna()
            if task == "regression":
                if not pd.api.types.is_numeric_dtype(df[target]):
                    errors.append(f"Regression requires a numeric target, but '{target}' is not numeric.")
                elif y.nunique() < 2:
                    errors.append(f"Regression target '{target}' must have at least 2 distinct numeric values.")
            elif task == "classification":
                if y.nunique() < 2:
                    errors.append(f"Classification target '{target}' needs at least 2 classes.")
                elif y.nunique() > MAX_CLASSIFICATION_CLASSES:
                    errors.append(
                        f"Classification target '{target}' has {y.nunique()} distinct classes. "
                        f"Choose a categorical target with no more than {MAX_CLASSIFICATION_CLASSES} classes "
                        "so the confusion matrix remains interpretable."
                    )
                else:
                    vc = y.value_counts()
                    small_classes = vc[vc < 2]
                    if not small_classes.empty:
                        warnings.append(
                            f"Some classes in '{target}' have fewer than 2 rows ({dict(small_classes)}), which can make train/test splitting unreliable."
                        )

    if not predictors:
        errors.append("Select at least one predictor/feature column.")
    else:
        for col in predictors:
            if col not in df.columns:
                errors.append(f"Predictor '{col}' does not exist in the dataset.")
                continue
            if DatasetState.is_likely_id(df[col]):
                errors.append(
                    f"Column '{col}' appears to be an identifier/ID column and should not be used as a feature."
                )

    return len(errors) == 0, errors, warnings


def build_leak_free_splits_and_preprocessor(
    df: pd.DataFrame,
    predictors: list[str],
    target: str,
    test_size: float,
    random_seed: int,
    scale_numeric: bool = True,
    encode_categorical: bool = True,
    stratify: bool = False,
):
    """
    Splits BEFORE fitting any imputer, scaler, or encoder to prevent data leakage.
    """
    model_df = df[predictors + [target]].dropna(subset=[target]).copy()
    X = model_df[predictors]
    y = model_df[target]

    strat_arg = y if stratify and y.nunique() > 1 and y.value_counts().min() >= 2 else None
    try:
        X_train, X_test, y_train, y_test = train_test_split(
            X,
            y,
            test_size=test_size,
            random_state=random_seed,
            stratify=strat_arg,
        )
    except ValueError:
        X_train, X_test, y_train, y_test = train_test_split(
            X,
            y,
            test_size=test_size,
            random_state=random_seed,
            stratify=None,
        )

    num_cols = [c for c in predictors if pd.api.types.is_numeric_dtype(X_train[c])]
    cat_cols = [c for c in predictors if c not in num_cols]

    transformers = []
    if num_cols:
        num_steps = [("imputer", SimpleImputer(strategy="median"))]
        if scale_numeric:
            num_steps.append(("scaler", StandardScaler()))
        transformers.append(("num", Pipeline(num_steps), num_cols))

    if cat_cols:
        if encode_categorical:
            cat_pipe = Pipeline([
                ("imputer", SimpleImputer(strategy="most_frequent")),
                ("ohe", OneHotEncoder(handle_unknown="ignore", sparse_output=False)),
            ])
            transformers.append(("cat", cat_pipe, cat_cols))
        else:
            transformers.append(("cat_drop", "drop", cat_cols))

    preprocessor = ColumnTransformer(transformers=transformers, remainder="drop")
    return X_train, X_test, y_train, y_test, preprocessor