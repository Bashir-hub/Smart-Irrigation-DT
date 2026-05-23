"""
env.py

Final Production Version
Multi-Zone Smart Irrigation Environment
Using LSTM-based Digital Twin Prediction

• Positive reward design
• Target moisture = 0.35
• Natural soil drying included
• Multi-zone control (4 valves)
• Fully scaled (0–1)
"""

import gymnasium as gym
from gymnasium import spaces
import numpy as np
import joblib
from tensorflow.keras.models import load_model


class IrrigationEnv(gym.Env):
    """
    Multi-zone irrigation RL environment (Final Version).
    """

    def __init__(self):

        super(IrrigationEnv, self).__init__()

        # ==============================
        # Load trained LSTM model
        # ==============================
        self.lstm_model = load_model("../models/lstm_soil_predictor.keras")

        # ==============================
        # Load saved scaler
        # ==============================
        self.scaler = joblib.load("../data/scalers/lstm_scaler.pkl")

        # ==============================
        # Environment configuration
        # ==============================
        self.num_zones = 4
        self.num_features = 7
        self.lookback = 24
        self.target_moisture = 0.35

        # ==============================
        # Action space (4 valves)
        # ==============================
        self.action_space = spaces.Box(
            low=0.0,
            high=1.0,
            shape=(self.num_zones,),
            dtype=np.float32
        )

        # ==============================
        # Observation space
        # 4 moisture + 3 climate
        # ==============================
        self.observation_space = spaces.Box(
            low=0.0,
            high=1.0,
            shape=(self.num_features,),
            dtype=np.float32
        )

        # Internal state
        self.state = None
        self.history = None
        self.current_step = 0
        self.max_steps = 200

    # ==================================
    # Reset Environment
    # ==================================
    def reset(self, seed=None, options=None):

        super().reset(seed=seed)

        self.current_step = 0

        # Random initial scaled state
        self.state = np.random.uniform(
            low=0.25,
            high=0.45,
            size=(self.num_features,)
        ).astype(np.float32)

        # Initialize LSTM history buffer
        self.history = np.tile(self.state, (self.lookback, 1))

        return self.state, {}

    # ==================================
    # Step Function
    # ==================================
    def step(self, action):

        self.current_step += 1

        # Ensure valid action
        action = np.clip(action, 0, 1)

        # -----------------------------
        # Current moisture
        # -----------------------------
        moisture = self.state[:self.num_zones]

        # -----------------------------
        # Natural drying effect
        # -----------------------------
        moisture = moisture - 0.01
        moisture = np.clip(moisture, 0, 1)

        # -----------------------------
        # Apply irrigation effect
        # -----------------------------
        moisture = moisture + 0.05 * action
        moisture = np.clip(moisture, 0, 1)

        # Climate unchanged
        climate = self.state[self.num_zones:]

        # Update temporary state
        self.state = np.concatenate([moisture, climate]).astype(np.float32)

        # -----------------------------
        # Update LSTM history
        # -----------------------------
        self.history = np.vstack([self.history[1:], self.state])

        # -----------------------------
        # Predict next moisture via LSTM
        # -----------------------------
        lstm_input = np.expand_dims(self.history, axis=0)
        predicted_moisture = self.lstm_model.predict(lstm_input, verbose=0)[0]

        # Update moisture state
        self.state[:self.num_zones] = predicted_moisture

        # ====================================================
        # POSITIVE REWARD DESIGN
        # ====================================================
        target = self.target_moisture

        # 1️⃣ Accuracy reward (0 to 1)
        accuracy_reward = 1 - np.abs(predicted_moisture - target)

        # 2️⃣ Water efficiency reward (encourage less water)
        water_efficiency = 1 - np.mean(action)

        # 3️⃣ Stability bonus (tight control band)
        if np.all(np.abs(predicted_moisture - target) < 0.02):
            stability_bonus = 1.0
        else:
            stability_bonus = 0.0

        # Final positive reward
        reward = (
            2.0 * np.mean(accuracy_reward)
            + 0.5 * water_efficiency
            + stability_bonus
        )

        # -----------------------------
        # Termination
        # -----------------------------
        terminated = False
        truncated = self.current_step >= self.max_steps

        return self.state, float(reward), terminated, truncated, {}