"""
services/rl_service.py

Runs SAC RL agent inference.
Takes the current scaled state (7,) and returns valve actions (4,).
Also builds the human-readable zone decision summary.
"""

import numpy as np

from config import TARGET_MOISTURE, NUM_ZONES
from core.model_loader import model_loader


def run_rl_decision(
    scaled_prediction: np.ndarray,   # (4,) LSTM output — scaled moisture
    scaled_sequence: np.ndarray,     # (24, 7) — full scaled sequence
) -> dict:
    """
    Build the SAC observation vector and run inference.

    Observation = [zone1_moisture, zone2_moisture, zone3_moisture,
                   zone4_moisture, temperature, humidity, dew_point]
    All values are scaled (0–1).

    Parameters
    ----------
    scaled_prediction : np.ndarray  (4,)
        LSTM predicted scaled moisture for 4 zones

    scaled_sequence : np.ndarray  (24, 7)
        Full scaled feature sequence (last row = most recent climate)

    Returns
    -------
    dict with keys:
        actions      : np.ndarray (4,) — valve opening levels 0-1
        observation  : np.ndarray (7,) — full SAC input state
    """

    # Latest climate values from last row of sequence (temp, hum, dew)
    latest_climate = scaled_sequence[-1, 4:]   # (3,)

    # Build observation: [4 predicted moisture + 3 climate]
    observation = np.concatenate(
        [scaled_prediction, latest_climate]
    ).astype(np.float32)               # (7,)

    # SAC inference
    actions = model_loader.predict_sac(observation)   # (4,) in [0, 1]

    return {
        "actions": actions,
        "observation": observation,
    }


def build_zone_decisions(
    actions: np.ndarray,               # (4,) valve levels
    real_prediction: np.ndarray,       # (4,) real moisture values
    current_real: np.ndarray,          # (4,) current real moisture
) -> list[dict]:
    """
    Convert raw SAC actions into human-readable zone decisions
    for the mobile app.

    Returns
    -------
    list of 4 dicts, one per zone:
    {
        "zone": 1,
        "current_moisture_pct": 28.3,
        "predicted_moisture_pct": 26.1,
        "target_moisture_pct": 35.0,
        "needs_irrigation": True,
        "valve_opening_pct": 74.2,
        "moisture_deficit_pct": 8.9,
        "status": "DRY"          # DRY | OK | WET
    }
    """
    target_real = TARGET_MOISTURE * 100.0   # assumes data is 0–1 scale
    # If your real moisture is already in %, adjust accordingly

    zone_decisions = []

    for i in range(NUM_ZONES):
        current_pct   = float(current_real[i])
        predicted_pct = float(real_prediction[i])
        valve_pct     = float(actions[i]) * 100.0
        deficit_pct   = max(0.0, target_real - predicted_pct)

        # ── Status label (must come BEFORE needs_irr) ─────────────
        if predicted_pct < 30.0:
            status = "DRY"
        elif predicted_pct > 45.0:
            status = "WET"
        else:
            status = "OK"

        # ── Force valve to 0 if zone is not DRY ───────────────────
        if status != "DRY":
            valve_pct = 0.0

        # ── needs_irr AFTER status is set ─────────────────────────
        needs_irr = (valve_pct > 5.0) and (status == "DRY")

        zone_decisions.append({
            "zone": i + 1,
            "current_moisture_pct": round(current_pct, 1),
            "predicted_moisture_pct": round(predicted_pct, 1),
            "target_moisture_pct": round(target_real, 1),
            "needs_irrigation": needs_irr,
            "valve_opening_pct": round(valve_pct, 1),
            "moisture_deficit_pct": round(deficit_pct, 1),
            "status": status,
    })

    return zone_decisions