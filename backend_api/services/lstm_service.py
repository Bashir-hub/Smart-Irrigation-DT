"""
services/lstm_service.py

Handles the full LSTM prediction pipeline:
  raw DataFrame → scale → build sequence → predict → inverse scale
"""

import numpy as np
import pandas as pd

from config import FEATURE_COLUMNS, LOOKBACK, NUM_FEATURES
from core.model_loader import model_loader


def run_lstm_prediction(df: pd.DataFrame) -> dict:
    """
    Given a DataFrame of the last 24 sensor readings (raw, unscaled),
    run the LSTM and return predicted moisture for all 4 zones.

    Parameters
    ----------
    df : pd.DataFrame
        Shape (24, 7) — raw sensor values in FEATURE_COLUMNS order

    Returns
    -------
    dict with keys:
        scaled_prediction   : np.ndarray (4,)  — scaled (used by SAC)
        real_prediction     : np.ndarray (4,)  — real moisture values
        scaled_sequence     : np.ndarray (24,7)— full scaled sequence
    """

    if len(df) < LOOKBACK:
        raise ValueError(
            f"Need at least {LOOKBACK} rows for LSTM input. "
            f"Got {len(df)}."
        )

    # ── Step 1: Scale all 7 features ──────────────────────────────────
    raw_array = df[FEATURE_COLUMNS].values.astype(np.float32)  # (24, 7)
    scaled_array = model_loader.scale_features(raw_array)       # (24, 7)

    # ── Step 2: Build LSTM input sequence ─────────────────────────────
    sequence = scaled_array[-LOOKBACK:]                         # (24, 7)
    lstm_input = np.expand_dims(sequence, axis=0)               # (1, 24, 7)

    # ── Step 3: Predict ───────────────────────────────────────────────
    scaled_prediction = model_loader.predict_lstm(lstm_input)   # (4,)

    # ── Step 4: Inverse transform to real moisture values ─────────────
    real_prediction = model_loader.inverse_scale_targets(
        scaled_prediction
    )      
    # If inverse gives 0-1, multiply back to percentage
    if real_prediction.max() <= 1.0:
       real_prediction = real_prediction * 100.0                                                      # (4,)

    return {
        "scaled_prediction": scaled_prediction,
        "real_prediction": real_prediction,
        "scaled_sequence": scaled_array,
    }
