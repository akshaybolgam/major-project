import json
import os
from pathlib import Path
from typing import Dict, Tuple

import joblib
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import GradientBoostingClassifier, RandomForestClassifier
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
)
from sklearn.model_selection import GridSearchCV, StratifiedKFold, train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVC

from .graph_features import compute_graph_metrics
from .preprocessing import build_profile_text, clean_text


BASE_DIR = Path(__file__).resolve().parents[2]
DATASETS_DIR = BASE_DIR / "datasets"
ARTIFACTS_DIR = BASE_DIR / "backend" / "ml_model" / "artifacts"


def _load_datasets() -> pd.DataFrame:
    """
    Load users.csv (real) and fusers.csv (fake) from the datasets directory,
    merge, and return a single labeled DataFrame.

    Expected columns (can be a superset):
    - username
    - bio
    - tweets
    - followers_count
    - following_count
    - tweet_count
    - profile_image_flag
    - account_age_days
    """
    real_path = DATASETS_DIR / "users.csv"
    fake_path = DATASETS_DIR / "fusers.csv"

    if not real_path.exists() or not fake_path.exists():
        raise FileNotFoundError(
            f"Expected datasets at {real_path} and {fake_path}. "
            "Please place your real and fake CSV files in the datasets/ directory."
        )

    real_df = pd.read_csv(real_path)
    fake_df = pd.read_csv(fake_path)

    real_df = real_df.copy()
    fake_df = fake_df.copy()
    real_df["label"] = 0
    fake_df["label"] = 1

    df = pd.concat([real_df, fake_df], ignore_index=True)
    df = df.sample(frac=1.0, random_state=42).reset_index(drop=True)
    return df


def _prepare_features(df: pd.DataFrame) -> Tuple[np.ndarray, np.ndarray, ColumnTransformer]:
    """
    Construct text + behavioural features using a ColumnTransformer that
    can later be reused for inference.
    """
    df = df.copy()

    # ------------------------------------------------------------------
    # Canonicalise text columns across different dataset schemas
    # ------------------------------------------------------------------
    # Username: prefer explicit username, then Twitter-style fields.
    if "username" in df.columns:
        username_series = df["username"]
    elif "screen_name" in df.columns:
        username_series = df["screen_name"]
    elif "name" in df.columns:
        username_series = df["name"]
    else:
        username_series = pd.Series("", index=df.index)
    df["username"] = username_series.astype(str)

    # Bio / description: prefer explicit bio, then generic description.
    if "bio" in df.columns:
        bio_series = df["bio"]
    elif "description" in df.columns:
        bio_series = df["description"]
    else:
        bio_series = pd.Series("", index=df.index)
    df["bio"] = bio_series.astype(str)

    # Tweets text: use existing tweets column if present, otherwise empty.
    if "tweets" in df.columns:
        tweets_series = df["tweets"].astype(str)
    else:
        tweets_series = pd.Series("", index=df.index)
    df["tweets"] = tweets_series

    # Build a single cleaned text field
    df["combined_text"] = df.apply(
        lambda row: clean_text(
            build_profile_text(
                row.get("username", ""),
                row.get("bio", ""),
                row.get("tweets", ""),
            )
        ),
        axis=1,
    )

    # Helper to safely obtain numeric series from multiple possible columns
    def _safe_numeric(candidates, default=0):
        for col in candidates:
            if col in df.columns:
                series = pd.to_numeric(df[col], errors="coerce")
                return series.fillna(default)
        return pd.Series(default, index=df.index)

    # Followers / following / tweet counts
    df["followers_count"] = _safe_numeric(["followers_count"])
    # Some datasets use "friends_count" instead of "following_count"
    df["following_count"] = _safe_numeric(["following_count", "friends_count"])
    # Twitter-style datasets often expose "statuses_count" as total posts
    df["tweet_count"] = _safe_numeric(["tweet_count", "statuses_count"])

    # Account age in days: either direct numeric column or derived from dates
    if "account_age_days" in df.columns:
        df["account_age_days"] = _safe_numeric(["account_age_days"])
    else:
        created = pd.to_datetime(df.get("created_at"), errors="coerce", utc=True)
        updated = pd.to_datetime(df.get("updated"), errors="coerce", utc=True)
        if updated.isna().all():
            # Fall back to "now" if no explicit updated timestamp is provided
            updated = pd.Series(pd.Timestamp.utcnow(), index=df.index)
        age_days = (updated - created).dt.total_seconds() / 86400.0
        df["account_age_days"] = age_days.fillna(0).clip(lower=0)

    # Text lengths and ratios
    df["bio_length"] = df["bio"].astype(str).str.len()
    df["username_length"] = df["username"].astype(str).str.len()
    df["followers_following_ratio"] = df.apply(
        lambda r: r["followers_count"] / (r["following_count"] + 1), axis=1
    )

    # Profile image flag: prefer explicit boolean, otherwise infer from URL columns
    if "profile_image_flag" in df.columns or "has_profile_image" in df.columns:
        flag_series = df.get("profile_image_flag", df.get("has_profile_image"))
        df["has_profile_image"] = flag_series.apply(
            lambda v: 1 if str(v).strip().lower() in {"1", "true", "yes", "y"} else 0
        )
    else:
        img_series = df.get("profile_image_url", df.get("profile_image_url_https"))
        df["has_profile_image"] = img_series.apply(
            lambda v: 1
            if isinstance(v, str) and v.strip().lower() not in {"", "null", "none"}
            else 0
        )

    # ------------------------------------------------------------------
    # Graph-based social network analysis features
    # ------------------------------------------------------------------
    graph_metrics = compute_graph_metrics(df)
    df = pd.concat([df, graph_metrics], axis=1)

    # Behavioural + graph numeric features used by the model
    numeric_features = [
        "followers_count",
        "following_count",
        "tweet_count",
        "bio_length",
        "username_length",
        "followers_following_ratio",
        "account_age_days",
        "has_profile_image",
        "graph_degree_centrality",
        "graph_clustering_coefficient",
        "graph_betweenness_centrality",
    ]

    text_feature = "combined_text"

    text_transformer = TfidfVectorizer(
        ngram_range=(1, 2),
        max_features=5000,
    )

    numeric_transformer = Pipeline(
        steps=[
            ("scaler", StandardScaler()),
        ]
    )

    preprocessor = ColumnTransformer(
        transformers=[
            ("text", text_transformer, text_feature),
            ("num", numeric_transformer, numeric_features),
        ],
        remainder="drop",
    )

    X = df[[text_feature] + numeric_features]
    y = df["label"].values
    return X, y, preprocessor


def _build_model_pipelines(preprocessor: ColumnTransformer) -> Dict[str, Pipeline]:
    """
    Define candidate model pipelines for comparison.
    """
    models = {
        "log_reg": Pipeline(
            steps=[
                ("pre", preprocessor),
                (
                    "clf",
                    LogisticRegression(
                        max_iter=1000,
                        n_jobs=-1,
                        class_weight="balanced",
                    ),
                ),
            ]
        ),
        "rf": Pipeline(
            steps=[
                ("pre", preprocessor),
                (
                    "clf",
                    RandomForestClassifier(
                        n_estimators=200,
                        random_state=42,
                        class_weight="balanced",
                    ),
                ),
            ]
        ),
        "gb": Pipeline(
            steps=[
                ("pre", preprocessor),
                (
                    "clf",
                    GradientBoostingClassifier(
                        random_state=42,
                    ),
                ),
            ]
        ),
        "svm": Pipeline(
            steps=[
                ("pre", preprocessor),
                (
                    "clf",
                    SVC(
                        probability=True,
                        class_weight="balanced",
                    ),
                ),
            ]
        ),
    }
    return models


def _build_param_grids() -> Dict[str, Dict]:
    """
    Hyperparameter grids for GridSearchCV for each model.
    These are intentionally modest to keep training time reasonable.
    """
    return {
        "log_reg": {
            "clf__C": [0.1, 1.0, 10.0],
            "clf__penalty": ["l2"],
        },
        "rf": {
            "clf__n_estimators": [100, 200],
            "clf__max_depth": [None, 10, 20],
        },
        "gb": {
            "clf__n_estimators": [100, 200],
            "clf__learning_rate": [0.05, 0.1],
            "clf__max_depth": [3, 5],
        },
        "svm": {
            "clf__C": [0.5, 1.0],
            "clf__kernel": ["linear", "rbf"],
        },
    }


def train_and_select_model() -> Dict:
    """
    Full training pipeline:
    - load & label datasets
    - build features (text + behaviour)
    - train/test split
    - cross-validated hyperparameter tuning for multiple models
    - select best by F1 score
    - persist best model and metrics
    """
    df = _load_datasets()
    if df.empty:
        raise ValueError("Combined dataset is empty. Please provide non-empty CSV files.")

    X, y, preprocessor = _prepare_features(df)

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )

    models = _build_model_pipelines(preprocessor)
    param_grids = _build_param_grids()

    cv = StratifiedKFold(n_splits=3, shuffle=True, random_state=42)

    best_model_name = None
    best_estimator = None
    best_score = -1.0
    all_results = {}

    for name, pipeline in models.items():
        grid = GridSearchCV(
            estimator=pipeline,
            param_grid=param_grids.get(name, {}),
            scoring="f1",
            cv=cv,
            n_jobs=-1,
        )
        grid.fit(X_train, y_train)

        y_pred = grid.predict(X_test)
        y_proba = (
            grid.predict_proba(X_test)[:, 1] if hasattr(grid, "predict_proba") else None
        )

        metrics = {
            "best_params": grid.best_params_,
            "cv_best_score": float(grid.best_score_),
            "accuracy": float(accuracy_score(y_test, y_pred)),
            "precision": float(precision_score(y_test, y_pred)),
            "recall": float(recall_score(y_test, y_pred)),
            "f1": float(f1_score(y_test, y_pred)),
            "confusion_matrix": confusion_matrix(y_test, y_pred).tolist(),
            "classification_report": classification_report(y_test, y_pred, output_dict=True),
        }

        if y_proba is not None:
            metrics["y_proba_head"] = y_proba[:10].tolist()

        all_results[name] = metrics

        if metrics["f1"] > best_score:
            best_score = metrics["f1"]
            best_model_name = name
            best_estimator = grid.best_estimator_

    if best_estimator is None or best_model_name is None:
        raise RuntimeError("Failed to train any model successfully.")

    ARTIFACTS_DIR.mkdir(parents=True, exist_ok=True)

    model_path = ARTIFACTS_DIR / "model.pkl"
    joblib.dump(best_estimator, model_path)

    # Persist metrics for dashboard / reports
    metrics_path = ARTIFACTS_DIR / "metrics.json"
    with open(metrics_path, "w", encoding="utf-8") as f:
        json.dump(
            {
                "best_model": best_model_name,
                "best_model_metrics": all_results[best_model_name],
                "all_models": all_results,
            },
            f,
            indent=2,
        )

    # Optionally, extract feature importances / coefficients
    feature_importances = {}
    clf = best_estimator.named_steps.get("clf")
    if hasattr(clf, "feature_importances_"):
        feature_importances["type"] = "tree"
        feature_importances["values"] = clf.feature_importances_.tolist()
    elif hasattr(clf, "coef_"):
        feature_importances["type"] = "linear"
        feature_importances["values"] = clf.coef_.ravel().tolist()

    if feature_importances:
        feature_path = ARTIFACTS_DIR / "feature_importances.json"
        with open(feature_path, "w", encoding="utf-8") as f:
            json.dump(feature_importances, f, indent=2)

    # ------------------------------------------------------------------
    # EDA Metrics for Dashboard (Correlation & Class Distribution)
    # ------------------------------------------------------------------
    # 1. Class Distribution
    class_counts = df["label"].value_counts().to_dict()
    # Map 0 -> Real, 1 -> Fake for clearer JSON keys
    class_dist = {
        "Real": class_counts.get(0, 0),
        "Fake": class_counts.get(1, 0),
    }

    # 2. Correlation Matrix (Numeric features only)
    # Filter only the numeric columns used in training + label
    numeric_features = [
        "followers_count",
        "following_count",
        "tweet_count",
        "bio_length",
        "username_length",
        "followers_following_ratio",
        "account_age_days",
        "has_profile_image",
        "graph_degree_centrality",
        "graph_clustering_coefficient",
        "graph_betweenness_centrality",
    ]
    eda_columns = numeric_features + ["label"]
    # Ensure they exist in df
    eda_df = df[[c for c in eda_columns if c in df.columns]]
    correlation_matrix = eda_df.corr().round(2).to_dict()

    eda_metrics = {
        "class_distribution": class_dist,
        "correlation_matrix": correlation_matrix,
    }

    # 3. Feature Averages (Real vs Fake)
    # Calculate mean of numeric features grouped by label
    feature_avgs = eda_df.groupby("label").mean().to_dict()
    # Structure: {feature_name: {0: val, 1: val}, ...}
    # We want it to be easier to plot: {"Real": {feature: val...}, "Fake": {feature: val...}}
    
    real_avgs = {k: v[0] for k, v in feature_avgs.items()}
    fake_avgs = {k: v[1] for k, v in feature_avgs.items()}
    
    eda_metrics["feature_averages"] = {
        "Real": real_avgs,
        "Fake": fake_avgs
    }

    # Update or Create a new file for EDA metrics?
    # We can just append it to metrics.json or a new eda.json.
    # Let's add it to metrics.json for simplicity in fetching.
    
    # Re-read metrics.json, update, and save
    if metrics_path.exists():
        with open(metrics_path, "r", encoding="utf-8") as f:
            existing_metrics = json.load(f)
        
        existing_metrics["eda"] = eda_metrics
        
        with open(metrics_path, "w", encoding="utf-8") as f:
            json.dump(existing_metrics, f, indent=2)

    return {
        "model_path": str(model_path),
        "metrics_path": str(metrics_path),
        "best_model_name": best_model_name,
        "best_f1": best_score,
        "all_results": all_results,
        "eda_metrics": eda_metrics,
    }


if __name__ == "__main__":
    summary = train_and_select_model()
    print(json.dumps(summary, indent=2))

