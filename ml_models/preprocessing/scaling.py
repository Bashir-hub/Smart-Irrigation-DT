"""
scaling.py

Handles feature and target scaling for LSTM training.
This ensures consistent normalization across:

- LSTM training
- RL environment
- Backend API
- IoT integration
"""

import os
import joblib
import numpy as np
from sklearn.preprocessing import MinMaxScaler


def fit_and_save_scalers(df, feature_columns, target_columns, save_dir):
    """
    Fits MinMaxScaler on feature and target columns
    and saves them to disk.

    IMPORTANT:
    - Fit ONLY once during training
    - Reuse during inference and RL

    Parameters:
        df (pd.DataFrame)
        feature_columns (list)
        target_columns (list)
        save_dir (str)
    """

    # Create directory if not exists
    os.makedirs(save_dir, exist_ok=True)

    # Initialize scalers
    feature_scaler = MinMaxScaler(feature_range=(0, 1))
    target_scaler = MinMaxScaler(feature_range=(0, 1))

    # Fit scalers on raw dataframe columns
    feature_scaler.fit(df[feature_columns])
    target_scaler.fit(df[target_columns])

    # Save scalers to disk
    joblib.dump(feature_scaler, os.path.join(save_dir, "feature_scaler.pkl"))
    joblib.dump(target_scaler, os.path.join(save_dir, "target_scaler.pkl"))

    print("✅ Scalers fitted and saved.")

    return feature_scaler, target_scaler


def load_scalers(save_dir):
    """
    Loads previously saved scalers.
    Used in RL and backend.
    """

    feature_scaler = joblib.load(os.path.join(save_dir, "feature_scaler.pkl"))
    target_scaler = joblib.load(os.path.join(save_dir, "target_scaler.pkl"))

    return feature_scaler, target_scaler


def transform_features(df, scaler, feature_columns):
    """
    Applies feature scaling.
    """

    scaled_values = scaler.transform(df[feature_columns])
    df[feature_columns] = scaled_values
    return df


def transform_targets(df, scaler, target_columns):
    """
    Applies target scaling.
    """

    scaled_values = scaler.transform(df[target_columns])
    df[target_columns] = scaled_values
    return df


def inverse_transform_targets(scaled_array, scaler):
    """
    Converts scaled predictions back to real moisture values.
    Used during evaluation and RL reward calculation.
    """

    return scaler.inverse_transform(scaled_array)