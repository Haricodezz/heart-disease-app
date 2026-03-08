"""
predictor.py
------------
Backend prediction engine.
Completely decoupled from Streamlit – can be used in any Python context
(API, CLI, notebooks, tests, etc.).
"""

import pandas as pd
import numpy as np
import warnings
from model_loader import load_model, load_encoders, get_encoder_classes

# Suppress sklearn version mismatch warnings from pickle
warnings.filterwarnings("ignore", category=UserWarning)

# ── Column order must match the order used during model training ───────────────
FEATURE_COLUMNS = [
    "Age", "Sex", "ChestPainType", "RestingBP", "Cholesterol",
    "FastingBS", "RestingECG", "MaxHR", "ExerciseAngina", "Oldpeak", "ST_Slope",
]

# Columns that require LabelEncoder transformation
CATEGORICAL_COLUMNS = [
    "Sex", "ChestPainType", "FastingBS",
    "RestingECG", "ExerciseAngina", "ST_Slope",
]

# ── Module-level cache (loaded once per process) ───────────────────────────────
_model    = None
_encoders = None


def load_resources():
    """
    Lazy-load the model and encoders into module-level cache.
    Calling this function multiple times is safe (no-op after first call).
    """
    global _model, _encoders
    if _model is None:
        _model    = load_model()
        _encoders = load_encoders()


def encode_inputs(raw_data: dict) -> pd.DataFrame:
    """
    Transform raw patient input into a model-ready DataFrame.

    Parameters
    ----------
    raw_data : dict
        Mapping of feature name → raw value (strings for categoricals,
        numbers for numerics).  FastingBS should be passed as int (0 or 1).

    Returns
    -------
    pd.DataFrame  One-row DataFrame with all features encoded and in the
                  correct column order.

    Raises
    ------
    ValueError  If an unknown category is supplied for any categorical column.
    """
    load_resources()

    data = dict(raw_data)           # shallow copy so we don't mutate the caller's dict

    for col in CATEGORICAL_COLUMNS:
        encoder = _encoders[col]
        val     = data[col]

        # FastingBS encoder was fitted on int64 values (0 / 1) – cast accordingly
        if col == "FastingBS":
            val = int(val)

        valid_classes = list(encoder.classes_)
        if val not in valid_classes:
            raise ValueError(
                f"Invalid value '{val}' for feature '{col}'. "
                f"Expected one of: {valid_classes}"
            )

        data[col] = encoder.transform([val])[0]

    df = pd.DataFrame([data], columns=FEATURE_COLUMNS)
    return df


def predict_heart_disease(raw_data: dict) -> dict:
    """
    Predict whether a patient has heart disease.

    Parameters
    ----------
    raw_data : dict
        Patient feature values (see FEATURE_COLUMNS for expected keys).

    Returns
    -------
    dict with keys:
        - "prediction"   : int  (1 = Heart Disease Risk, 0 = No Risk)
        - "label"        : str  ("Heart Disease Risk" | "No Heart Disease Risk")
        - "probability"  : float  Confidence score for the predicted class
        - "risk_score"   : float  Probability of heart disease (class 1)
    """
    load_resources()

    encoded_df = encode_inputs(raw_data)

    prediction   = int(_model.predict(encoded_df)[0])
    probabilities = _model.predict_proba(encoded_df)[0]   # [P(class=0), P(class=1)]
    risk_score   = float(probabilities[1])
    confidence   = float(probabilities[prediction])

    label = "Heart Disease Risk" if prediction == 1 else "No Heart Disease Risk"

    return {
        "prediction":  prediction,
        "label":       label,
        "probability": confidence,
        "risk_score":  risk_score,
    }


def get_valid_options() -> dict:
    """
    Return the valid dropdown options for every categorical feature.
    Useful for populating UI controls without hard-coding values.

    Returns
    -------
    dict  { column_name: [list of valid values] }
    """
    load_resources()
    return get_encoder_classes(_encoders)


# ── Quick smoke-test when run directly ────────────────────────────────────────
if __name__ == "__main__":
    sample = {
        "Age":            55,
        "Sex":            "M",
        "ChestPainType":  "ASY",
        "RestingBP":      140,
        "Cholesterol":    250,
        "FastingBS":      1,
        "RestingECG":     "Normal",
        "MaxHR":          130,
        "ExerciseAngina": "Y",
        "Oldpeak":        2.0,
        "ST_Slope":       "Flat",
    }

    result = predict_heart_disease(sample)
    print("Prediction result:", result)
