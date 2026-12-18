from dataclasses import dataclass
import numpy as np
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.decomposition import PCA
from sklearn.ensemble import RandomForestClassifier, RandomForestRegressor
from sklearn.linear_model import LogisticRegression, Ridge
from sklearn.metrics import (
    accuracy_score,
    confusion_matrix,
    mean_absolute_error,
    r2_score,
    silhouette_score,
)
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from core.preprocessing import build_leak_free_splits_and_preprocessor


@dataclass
class RegressionOutput:
    algorithm: str
    features: list[str]
    target: str
    train_rows: int
    test_rows: int
    random_seed: int
    mae: float
    r2: float
    y_test: np.ndarray
    y_pred: np.ndarray
    summary_text: str


@dataclass
class ClassificationOutput:
    algorithm: str
    features: list[str]
    target: str
    train_rows: int
    test_rows: int
    random_seed: int
    accuracy: float
    labels: list[str]
    cm: np.ndarray
    warnings: list[str]
    summary_text: str


@dataclass
class ClusteringOutput:
    algorithm: str
    features: list[str]
    n_clusters: int
    random_seed: int
    rows_used: int
    labels: np.ndarray
    cluster_counts: dict[int, int]
    silhouette: float | None
    coords_2d: np.ndarray
    plot_method: str
    summary_text: str


def run_regression(
    df: pd.DataFrame,
    predictors: list[str],
    target: str,
    algorithm: str,
    test_size: float,
    random_seed: int,
    scale_numeric: bool = True,
    encode_categorical: bool = True,
) -> RegressionOutput:
    X_train, X_test, y_train, y_test, prep = build_leak_free_splits_and_preprocessor(
        df=df,
        predictors=predictors,
        target=target,
        test_size=test_size,
        random_seed=random_seed,
        scale_numeric=scale_numeric,
        encode_categorical=encode_categorical,
        stratify=False,
    )

    if algorithm == "Random Forest Regressor":
        estimator = RandomForestRegressor(n_estimators=150, random_state=random_seed)
    else:
        estimator = Ridge(alpha=1.0, random_state=random_seed)

    pipe = Pipeline([
        ("prep", prep),
        ("model", estimator),
    ])
    pipe.fit(X_train, y_train)
    y_pred = pipe.predict(X_test)

    y_test_arr = pd.to_numeric(y_test, errors="coerce").to_numpy(dtype=float)
    y_pred_arr = np.asarray(y_pred, dtype=float)
    mae = float(mean_absolute_error(y_test_arr, y_pred_arr))
    r2 = float(r2_score(y_test_arr, y_pred_arr))

    summary = (
        f"Trained {algorithm} (seed={random_seed}) on {len(X_train):,} rows and evaluated on {len(X_test):,} held-out rows "
        f"using {len(predictors)} feature(s) to predict '{target}'. Mean Absolute Error (MAE) is {mae:.4f} and R² is {r2:.4f}. "
        f"Note: Predictive performance reflects associations in this dataset and does not by itself prove causation."
    )

    return RegressionOutput(
        algorithm=algorithm,
        features=list(predictors),
        target=target,
        train_rows=len(X_train),
        test_rows=len(X_test),
        random_seed=random_seed,
        mae=mae,
        r2=r2,
        y_test=y_test_arr,
        y_pred=y_pred_arr,
        summary_text=summary,
    )


def run_classification(
    df: pd.DataFrame,
    predictors: list[str],
    target: str,
    algorithm: str,
    test_size: float,
    random_seed: int,
    scale_numeric: bool = True,
    encode_categorical: bool = True,
) -> ClassificationOutput:
    warnings_list: list[str] = []
    model_df = df[predictors + [target]].dropna(subset=[target]).copy()
    y_series = model_df[target].astype(str)
    vc = y_series.value_counts()

    min_class_count = int(vc.min())
    n_test = max(1, int(np.floor(len(model_df) * test_size)))
    if min_class_count < 2:
        warnings_list.append(
            f"Smallest class has only {min_class_count} sample(s); some classes may appear only in train or test."
        )
    if n_test < y_series.nunique():
        warnings_list.append(
            f"Test split has {n_test} row(s) across {y_series.nunique()} classes; test set may not cover every class."
        )

    X_train, X_test, y_train_raw, y_test_raw, prep = build_leak_free_splits_and_preprocessor(
        df=model_df.assign(**{target: y_series}),
        predictors=predictors,
        target=target,
        test_size=test_size,
        random_seed=random_seed,
        scale_numeric=scale_numeric,
        encode_categorical=encode_categorical,
        stratify=True,
    )

    y_train = y_train_raw.astype(str)
    y_test = y_test_raw.astype(str)

    if algorithm == "Random Forest Classifier":
        estimator = RandomForestClassifier(n_estimators=150, random_state=random_seed)
    else:
        estimator = LogisticRegression(max_iter=1000, random_state=random_seed)

    pipe = Pipeline([
        ("prep", prep),
        ("model", estimator),
    ])
    pipe.fit(X_train, y_train)
    y_pred = pipe.predict(X_test)

    labels = sorted(list(set(y_test.unique()).union(set(np.asarray(y_pred, dtype=str)))))
    acc = float(accuracy_score(y_test, y_pred))
    cm = confusion_matrix(y_test, y_pred, labels=labels)

    summary = (
        f"Trained {algorithm} (seed={random_seed}) on {len(X_train):,} training rows and tested on {len(X_test):,} test rows "
        f"to classify '{target}'. Overall test accuracy is {acc * 100:.2f}%. Check the confusion matrix to spot "
        f"class imbalance or specific classes that are frequently confused."
    )

    return ClassificationOutput(
        algorithm=algorithm,
        features=list(predictors),
        target=target,
        train_rows=len(X_train),
        test_rows=len(X_test),
        random_seed=random_seed,
        accuracy=acc,
        labels=labels,
        cm=cm,
        warnings=warnings_list,
        summary_text=summary,
    )


def run_clustering(
    df: pd.DataFrame,
    features: list[str],
    n_clusters: int,
    random_seed: int,
) -> ClusteringOutput:
    num_df = df[features].apply(pd.to_numeric, errors="coerce").dropna()
    if len(num_df) < n_clusters:
        raise ValueError(f"Need at least {n_clusters} complete numeric rows for {n_clusters} clusters; found {len(num_df)}.")

    scaler = StandardScaler()
    scaled = scaler.fit_transform(num_df.to_numpy(dtype=float))

    km = KMeans(n_clusters=n_clusters, n_init=10, random_state=random_seed)
    labels = km.fit_predict(scaled)

    unique_clusters = np.unique(labels)
    silhouette: float | None = None
    if len(unique_clusters) >= 2 and len(num_df) > len(unique_clusters):
        silhouette = float(silhouette_score(scaled, labels))

    if scaled.shape[1] == 1:
        coords_2d = np.column_stack([scaled[:, 0], np.zeros(len(scaled))])
        plot_method = "1 standardized feature on X-axis (Y-axis fixed at 0)"
    elif scaled.shape[1] == 2:
        coords_2d = scaled[:, :2]
        plot_method = f"Direct standardized 2D view of '{features[0]}' and '{features[1]}'"
    else:
        pca = PCA(n_components=2, random_state=random_seed)
        coords_2d = pca.fit_transform(scaled)
        var_pct = pca.explained_variance_ratio_.sum() * 100
        plot_method = f"PCA 2D projection of {len(features)} standardized features ({var_pct:.1f}% variance explained)"

    counts = {int(c): int((labels == c).sum()) for c in sorted(unique_clusters)}
    sil_str = f"Silhouette score is {silhouette:.3f}." if silhouette is not None else "Silhouette score is undefined for fewer than 2 clusters."

    summary = (
        f"Grouped {len(num_df):,} complete rows into k={n_clusters} clusters using K-Means (seed={random_seed}) "
        f"without using a target label. {sil_str} Visualization uses {plot_method}."
    )

    return ClusteringOutput(
        algorithm="K-Means",
        features=list(features),
        n_clusters=n_clusters,
        random_seed=random_seed,
        rows_used=len(num_df),
        labels=labels,
        cluster_counts=counts,
        silhouette=silhouette,
        coords_2d=coords_2d,
        plot_method=plot_method,
        summary_text=summary,
    )