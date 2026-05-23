"""
core/model_loader.py

Singleton loader for LSTM and SAC models.
Models are loaded ONCE at startup and reused across requests.
This avoids expensive repeated disk reads on every API call.
"""

import joblib
import numpy as np
from pathlib import Path
from tensorflow.keras.models import load_model
from stable_baselines3 import SAC

from config import (
    LSTM_MODEL_PATH,
    SAC_MODEL_PATH,
    SCALERS_DIR,
)


class ModelLoader:
    """
    Singleton that holds all ML models and scalers in memory.
    Instantiated once at FastAPI startup via lifespan.
    """

    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._loaded = False
        return cls._instance

    # ──────────────────────────────────────────
    # Public load method (called at startup)
    # ──────────────────────────────────────────
    def load_all(self):
        if self._loaded:
            return

        print("🔄  Loading LSTM model...")
        self.lstm = load_model(str(LSTM_MODEL_PATH))
        print(f"✅  LSTM loaded  →  input {self.lstm.input_shape}")

        print("🔄  Loading SAC agent...")
        # Strip .zip if present — SB3 adds it automatically
        sac_path = str(SAC_MODEL_PATH).replace(".zip", "")
        self.sac = SAC.load(sac_path)
        print("✅  SAC agent loaded")

        print("🔄  Loading scalers...")
        self.feature_scaler, self.target_scaler = self._load_scalers()
        print("✅  Scalers loaded")

        self._loaded = True
        print("🚀  All models ready.")

    # ──────────────────────────────────────────
    # Scaler loading  (handles both naming conventions)
    # ──────────────────────────────────────────
    def _load_scalers(self):
        scalers_path = Path(SCALERS_DIR)

        # Prefer feature_scaler / target_scaler (from scaling.py)
        feature_path = scalers_path / "feature_scaler.pkl"
        target_path  = scalers_path / "target_scaler.pkl"
        lstm_path    = scalers_path / "lstm_scaler.pkl"   # env.py convention

        if feature_path.exists() and target_path.exists():
            feature_scaler = joblib.load(feature_path)
            target_scaler  = joblib.load(target_path)
        elif lstm_path.exists():
            # Fallback: single scaler used for both
            feature_scaler = joblib.load(lstm_path)
            target_scaler  = joblib.load(lstm_path)
        else:
            raise FileNotFoundError(
                f"No scalers found in {scalers_path}. "
                "Expected feature_scaler.pkl + target_scaler.pkl "
                "or lstm_scaler.pkl"
            )

        return feature_scaler, target_scaler

    # ──────────────────────────────────────────
    # Inference helpers
    # ──────────────────────────────────────────
    def predict_lstm(self, sequence: np.ndarray) -> np.ndarray:
        """
        Run LSTM inference.

        Parameters
        ----------
        sequence : np.ndarray  shape (1, 24, 7)  — already scaled

        Returns
        -------
        predicted_scaled : np.ndarray  shape (4,)  — scaled moisture
        """
        return self.lstm.predict(sequence, verbose=0)[0]

    def predict_sac(self, observation: np.ndarray) -> np.ndarray:
        """
        Run SAC inference.

        Parameters
        ----------
        observation : np.ndarray  shape (7,)  — scaled state

        Returns
        -------
        action : np.ndarray  shape (4,)  — valve opening 0-1
        """
        action, _ = self.sac.predict(observation, deterministic=True)
        return np.clip(action, 0.0, 1.0)

    def scale_features(self, raw: np.ndarray) -> np.ndarray:
        """Scale raw (n, 7) array using feature_scaler."""
        return self.feature_scaler.transform(raw)

    def inverse_scale_targets(self, scaled: np.ndarray) -> np.ndarray:
        """Convert scaled moisture predictions back to real values."""
        return self.target_scaler.inverse_transform(
            scaled.reshape(1, -1)
        )[0]


# Global singleton instance
model_loader = ModelLoader()
