import numpy as np


def build_lstm_sequences(df, feature_columns, target_columns,
                         lookback=24, horizon=3):
    """
    Builds input-output sequences for LSTM time-series forecasting.

    Parameters:
        df (pd.DataFrame): Feature-engineered dataframe (time-sorted)
        feature_columns (list): Columns used as LSTM inputs
        target_columns (list): Columns to predict
        lookback (int): Number of past timesteps used as input
        horizon (int): Number of steps ahead to predict

    Returns:
        X (np.ndarray): Shape (samples, lookback, features)
        y (np.ndarray): Shape (samples, targets)
    """

    X, y = [], []

    data = df[feature_columns + target_columns].values

    for i in range(len(data) - lookback - horizon):
        # Input sequence (past)
        X.append(data[i:i + lookback, :len(feature_columns)])

        # Output target (future)
        y.append(data[i + lookback + horizon, len(feature_columns):])

    return np.array(X), np.array(y)