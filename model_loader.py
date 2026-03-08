"""
model_loader.py
---------------
Responsible for loading the trained ML model and all categorical encoders.
This module is shared by predictor.py and is completely independent of Streamlit.
"""

import os
import joblib

# ── Paths ──────────────────────────────────────────────────────────────────────
BASE_DIR = os.path.dirname(os.path.abspath(__file__))


def _pkl(filename: str) -> str:
    """Return the absolute path to a .pkl file in the project directory."""
    return os.path.join(BASE_DIR, filename)


# ── Loaders ────────────────────────────────────────────────────────────────────

def load_model():
    """Load and return the trained RandomForest model."""
    return joblib.load(_pkl("model.pkl"))


def load_encoders() -> dict:
    """
    Load all categorical LabelEncoders.

    Returns
    -------
    dict  Keys are the column names; values are the fitted LabelEncoder objects.
    """
    encoder_files = {
        "Sex":             "Sex_encoder.pkl",
        "ChestPainType":   "ChestPainType_encoder.pkl",
        "FastingBS":       "FastingBS_encoder.pkl",
        "RestingECG":      "RestingECG_encoder.pkl",
        "ExerciseAngina":  "ExerciseAngina_encoder.pkl",
        "ST_Slope":        "ST_Slope_encoder.pkl",
    }

    encoders = {}
    for column, filename in encoder_files.items():
        encoders[column] = joblib.load(_pkl(filename))

    return encoders


def get_encoder_classes(encoders: dict) -> dict:
    """
    Extract the valid class labels for every categorical column.

    Returns
    -------
    dict  { column_name: [list of valid string/int values] }
    """
    return {col: list(enc.classes_) for col, enc in encoders.items()}
