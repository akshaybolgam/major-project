import json
from pathlib import Path
from typing import Dict

import joblib
import numpy as np
import pandas as pd

from .preprocessing import build_profile_text, clean_text


BASE_DIR = Path(__file__).resolve().parents[2]
ARTIFACTS_DIR = BASE_DIR / "backend" / "ml_model" / "artifacts"


class ModelNotTrainedError(RuntimeError):
    """Raised when a prediction is requested but no trained model is available."""


def _load_model():
    model_path = ARTIFACTS_DIR / "model.pkl"
    if not model_path.exists():
        raise ModelNotTrainedError(
            f"Model artifact not found at {model_path}. "
            "Please train the model first via the training script or /train-model/ API."
        )
    return joblib.load(model_path)


def _load_metrics() -> Dict:
    metrics_path = ARTIFACTS_DIR / "metrics.json"
    if not metrics_path.exists():
        return {}
    with open(metrics_path, "r", encoding="utf-8") as f:
        return json.load(f)


def _load_feature_importances() -> Dict:
    """
    Load feature importance information persisted during training.
    May be empty if the underlying estimator does not expose importances.
    """
    path = ARTIFACTS_DIR / "feature_importances.json"
    if not path.exists():
        return {}
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def predict_profile(
    username: str,
    bio: str,
    tweets: str,
    followers: int,
    following: int,
    profile_image_flag: bool,
    account_age_days: int,
    tweet_count: int,
) -> Dict:
    """
    Run a single-profile prediction using the persisted model.
    Returns:
        {
          "prediction": "Fake" | "Real",
          "probability": float
        }
    """
    model = _load_model()

    text = clean_text(build_profile_text(username, bio, tweets))

    followers = int(followers or 0)
    following = int(following or 0)
    tweet_count = int(tweet_count or 0)
    account_age_days = int(account_age_days or 0)
    ratio = followers / (following + 1)
    has_profile_image = 1 if bool(profile_image_flag) else 0

    row = {
        "combined_text": text,
        "followers_count": followers,
        "following_count": following,
        "tweet_count": tweet_count,
        "bio_length": len(bio or ""),
        "username_length": len(username or ""),
        "followers_following_ratio": ratio,
        "account_age_days": account_age_days,
        "has_profile_image": has_profile_image,
    }

    df = pd.DataFrame([row])

    # Add graph features (isolated node assumption for single prediction)
    # These match the columns expected by the trained model.
    df["graph_degree_centrality"] = 0.0
    df["graph_clustering_coefficient"] = 0.0
    df["graph_betweenness_centrality"] = 0.0

    proba = None
    if hasattr(model, "predict_proba"):
        proba = float(model.predict_proba(df)[:, 1][0])
    pred = int(model.predict(df)[0])

    label = "Fake" if pred == 1 else "Real"
    prob = proba if proba is not None else float(pred)

    return {
        "prediction": label,
        "probability": prob,
    }


def get_training_metrics() -> Dict:
    """
    Helper used by the stats/report APIs to expose
    current model performance, confusion matrix, etc.
    """
    return _load_metrics()


def get_feature_importances() -> Dict:
    """
    Helper used by analytics endpoints to expose feature importance
    values for visualization on the dashboard.
    """
    return _load_feature_importances()

