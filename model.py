import logging
import os
import pickle

import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder

from Preprocessing import duration_to_float   # single source of truth

logger = logging.getLogger(__name__)

MODEL_PATH = "model.pkl"

# Logical sort order for the "stops" column (adjust if raw values differ)
_STOPS_ORDER = ["zero", "one", "two_or_more"]


# ══════════════════════════════════════════════════════════════════════════════
# FEATURE PREPARATION
# ══════════════════════════════════════════════════════════════════════════════

def prepare_features(df: pd.DataFrame):
    """
    Encode categoricals and return (X, y, feature_names, encoders).
    Uses LabelEncoder so single-row prediction is straightforward.
    """
    cat_cols = [
        "airline", "source_city", "destination_city",
        "departure_time", "arrival_time", "stops", "class",
    ]
    num_cols = ["duration", "days_left"]

    df_enc = df[cat_cols + num_cols + ["price"]].copy()

    # duration: "HH:MM" string → float hours  (shared utility)
    df_enc["duration"] = df_enc["duration"].apply(duration_to_float)

    encoders: dict[str, LabelEncoder] = {}
    for col in cat_cols:
        le = LabelEncoder()
        df_enc[col] = le.fit_transform(df_enc[col].astype(str))
        encoders[col] = le

    X = df_enc[cat_cols + num_cols]
    y = df_enc["price"]

    return X, y, cat_cols + num_cols, encoders


# ══════════════════════════════════════════════════════════════════════════════
# TRAIN
# ══════════════════════════════════════════════════════════════════════════════

def train(df: pd.DataFrame) -> dict:
    """
    Train a Random Forest on df, save model.pkl, and return the bundle dict.
    Call this once — afterwards use load().
    """
    logger.info("Preparing features …")
    X, y, feature_names, encoders = prepare_features(df)

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42
    )
    logger.info("Train rows: %d  |  Test rows: %d", len(X_train), len(X_test))
    logger.info("Training Random Forest …")

    model = RandomForestRegressor(
        n_estimators=200,
        max_depth=15,
        min_samples_leaf=5,
        n_jobs=-1,
        random_state=42,
    )
    model.fit(X_train, y_train)

    y_pred = model.predict(X_test)
    metrics = {
        "mae":  round(float(mean_absolute_error(y_test, y_pred)), 2),
        "rmse": round(float(np.sqrt(mean_squared_error(y_test, y_pred))), 2),
        "r2":   round(float(r2_score(y_test, y_pred)), 4),
    }
    logger.info("MAE=%.0f  RMSE=%.0f  R²=%.4f",
                metrics["mae"], metrics["rmse"], metrics["r2"])

    bundle = {
        "model":         model,
        "feature_names": feature_names,
        "encoders":      encoders,
        "metrics":       metrics,
    }
    with open(MODEL_PATH, "wb") as f:
        pickle.dump(bundle, f)
    logger.info("Model saved to %s", MODEL_PATH)
    return bundle


# ══════════════════════════════════════════════════════════════════════════════
# LOAD
# ══════════════════════════════════════════════════════════════════════════════

def load() -> dict:
    """Load model.pkl and return the bundle dict."""
    if not os.path.exists(MODEL_PATH):
        raise FileNotFoundError(
            "model.pkl not found. Run `python model.py` first."
        )
    with open(MODEL_PATH, "rb") as f:
        bundle = pickle.load(f)
    logger.info("Model loaded from %s", MODEL_PATH)
    return bundle


# ══════════════════════════════════════════════════════════════════════════════
# PREDICT
# ══════════════════════════════════════════════════════════════════════════════

def predict(bundle: dict, inputs: dict) -> float:
    """
    Predict price for a single flight.

    Parameters
    ----------
    bundle : dict  — returned by train() or load()
    inputs : dict  — keys:
        airline, source_city, destination_city,
        departure_time, arrival_time, stops, class,
        duration (float hours or "HH:MM" string), days_left (int)

    Returns
    -------
    float — predicted price in INR

    Raises
    ------
    ValueError  if any required key is missing from inputs.
    """
    model         = bundle["model"]
    feature_names = bundle["feature_names"]
    encoders      = bundle["encoders"]

    cat_cols = [
        "airline", "source_city", "destination_city",
        "departure_time", "arrival_time", "stops", "class",
    ]

    row: dict = {}
    for col in cat_cols:
        le  = encoders[col]
        val = str(inputs[col])
        if val in le.classes_:
            row[col] = int(le.transform([val])[0])
        else:
            logger.warning(
                "Unknown label '%s' for feature '%s'. Falling back to 0. "
                "Known values: %s",
                val, col, list(le.classes_),
            )
            row[col] = 0

    row["duration"]  = duration_to_float(inputs["duration"])
    row["days_left"] = int(inputs["days_left"])

    X_input = pd.DataFrame([row])[feature_names]
    price   = model.predict(X_input)[0]
    return round(float(price), 2)


# ══════════════════════════════════════════════════════════════════════════════
# OPTION LISTS  (used by layout.py to populate dropdowns)
# ══════════════════════════════════════════════════════════════════════════════

def _sort_stops(values: list) -> list:
    """
    Sort stop values in logical order (zero < one < two_or_more).
    Falls back to alphabetical for any unknown labels.
    """
    known = [v for v in _STOPS_ORDER if v in values]
    rest  = sorted(v for v in values if v not in _STOPS_ORDER)
    return known + rest


def get_options(df: pd.DataFrame) -> dict:
    """Return sorted unique values for every categorical input field."""
    return {
        "airline":          sorted(df["airline"].unique().tolist()),
        "source_city":      sorted(df["source_city"].unique().tolist()),
        "destination_city": sorted(df["destination_city"].unique().tolist()),
        "departure_time":   sorted(df["departure_time"].unique().tolist()),
        "arrival_time":     sorted(df["arrival_time"].unique().tolist()),
        "stops":            _sort_stops(df["stops"].unique().tolist()),
        "class":            sorted(df["class"].unique().tolist()),
    }


# ══════════════════════════════════════════════════════════════════════════════
# RUN DIRECTLY  →  python model.py
# ══════════════════════════════════════════════════════════════════════════════

if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(levelname)s  %(message)s")

    from Preprocessing import FlightPreprocessor

    df = (
        FlightPreprocessor("Flight Price Prediction.csv")
        .load()
        .drop_columns()
        .fix_duration()
        .get_dataframe()
    )

    bundle  = train(df)
    metrics = bundle["metrics"]

    print("\nFinal metrics:")
    print(f"  MAE  : {metrics['mae']:,.0f} INR")
    print(f"  RMSE : {metrics['rmse']:,.0f} INR")
    print(f"  R²   : {metrics['r2']}")
