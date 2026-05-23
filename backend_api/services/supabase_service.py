"""
services/supabase_service.py

All Supabase interactions live here.
Fetches sensor readings and logs feedback decisions.

Unit Conversion Note:
---------------------
Real sensors send:
  - Moisture      : percentage (0–100)
  - air_temperature: Celsius
  - Dew point     : Celsius
  - Humidity      : percentage (0–100) ✅ no conversion needed

Training data used:
  - Moisture      : decimal (0.12–0.47)
  - air_temperature: Kelvin (277–317K)
  - Dew point     : Kelvin (264–299K)

Conversions are applied in fetch_latest_readings() only.
fetch_single_latest() returns RAW values for mobile app display.
"""

import pandas as pd
from supabase import create_client, Client

from config import SUPABASE_URL, SUPABASE_KEY, SUPABASE_TABLE, FEATURE_COLUMNS, LOOKBACK


# ──────────────────────────────────────────────────────────────
# Supabase client
# ──────────────────────────────────────────────────────────────

def get_supabase_client() -> Client:
    """Create and return a Supabase client."""
    if not SUPABASE_URL or not SUPABASE_KEY:
        raise EnvironmentError(
            "SUPABASE_URL and SUPABASE_KEY must be set in .env"
        )
    return create_client(SUPABASE_URL, SUPABASE_KEY)


# ──────────────────────────────────────────────────────────────
# Unit conversion  (only for model inference — not for display)
# ──────────────────────────────────────────────────────────────

def convert_units_for_model(df: pd.DataFrame) -> pd.DataFrame:
    """
    Convert real sensor units to match training data units.

    Moisture        : % (0–100)  → decimal (0–1)
    air_temperature : Celsius    → Kelvin
    dew_point       : Celsius    → Kelvin
    humidity        : no change  (already 0–100 in training data)

    Applied ONLY before LSTM scaling and inference.
    Raw values are preserved in fetch_single_latest() for display.
    """
    df = df.copy()

    # Moisture: percentage → decimal
    for col in ["zone_1_moisture", "zone_2_moisture",
                "zone_3_moisture", "zone_4_moisture"]:
        if col in df.columns:
            df[col] = df[col] / 100.0

    # Temperature: Celsius → Kelvin
    if "air_temperature" in df.columns:
        df["air_temperature"] = df["air_temperature"] + 273.15

    # Dew point: Celsius → Kelvin
    if "dew_point" in df.columns:
        df["dew_point"] = df["dew_point"] + 273.15

    return df


# ──────────────────────────────────────────────────────────────
# Fetch last N rows  (for LSTM sequence)
# ──────────────────────────────────────────────────────────────

def fetch_latest_readings(n_rows: int = LOOKBACK) -> pd.DataFrame:
    """
    Fetch the most recent `n_rows` sensor readings from Supabase.

    Returns a DataFrame with columns in FEATURE_COLUMNS order,
    sorted oldest → newest (required for LSTM sequence),
    with units converted to match training data.

    Parameters
    ----------
    n_rows : int
        Number of rows to fetch (default = LOOKBACK = 24)

    Returns
    -------
    pd.DataFrame  shape (n_rows, 7)  — converted units, ready for scaling
    """
    client = get_supabase_client()

    response = (
        client
        .table(SUPABASE_TABLE)
        .select("*")
        .order("id", desc=True)    # newest first
        .limit(n_rows)
        .execute()
    )

    if not response.data:
        raise ValueError(
            f"No data found in table '{SUPABASE_TABLE}'. "
            "Check your Supabase connection and table name."
        )

    df = pd.DataFrame(response.data)

    # Reverse so sequence is oldest → newest
    df = df.iloc[::-1].reset_index(drop=True)

    # Validate all expected columns are present
    missing = [c for c in FEATURE_COLUMNS if c not in df.columns]
    if missing:
        raise ValueError(
            f"Missing columns in Supabase table: {missing}. "
            f"Available columns: {list(df.columns)}"
        )

    # Select only feature columns in correct order
    df = df[FEATURE_COLUMNS].astype(float)

    # ── Convert units to match training data ──────────────────
    df = convert_units_for_model(df)

    return df


# ──────────────────────────────────────────────────────────────
# Fetch single latest row  (for mobile app display)
# ──────────────────────────────────────────────────────────────

def fetch_single_latest() -> dict:
    """
    Fetch only the most recent single row for display on mobile app.

    Returns RAW sensor values (no unit conversion) so the mobile
    app shows the actual sensor readings as-is:
      - Moisture in % (0–100)
      - air_temperature in Celsius
      - Dew point in Celsius
      - Humidity in %

    Returns
    -------
    dict  with 7 raw sensor values using display-friendly key names
    """
    client = get_supabase_client()

    response = (
        client
        .table(SUPABASE_TABLE)
        .select("*")
        .order("id", desc=True)
        .limit(1)
        .execute()
    )

    if not response.data:
        raise ValueError("No sensor data found in Supabase.")

    row = response.data[0]

    # Return raw values — air_temperature mapped to 'temperature'
    # so it matches the SensorReading schema in schemas.py
    return {
        "zone_1_moisture": float(row["zone_1_moisture"]),
        "zone_2_moisture": float(row["zone_2_moisture"]),
        "zone_3_moisture": float(row["zone_3_moisture"]),
        "zone_4_moisture": float(row["zone_4_moisture"]),
        "air_temperature": float(row["air_temperature"]),  # display name
        "humidity":        float(row["humidity"]),
        "dew_point":       float(row["dew_point"]),
    }


# ──────────────────────────────────────────────────────────────
# Log human feedback
# ──────────────────────────────────────────────────────────────

def log_irrigation_feedback(
    zone: int,
    decision: str,                    # "approved" | "rejected"
    current_moisture: float,
    predicted_moisture: float,
    rl_action: float,
    human_override: float | None = None,
) -> None:
    """
    Log human approval/rejection feedback to Supabase.
    Used for offline RL retraining later.

    Parameters
    ----------
    zone               : 1-indexed zone number (1–4)
    decision           : "approved" or "rejected"
    current_moisture   : raw current moisture reading (%)
    predicted_moisture : LSTM predicted moisture (%)
    rl_action          : SAC valve opening level (0–1)
    human_override     : manual valve level if human overrides (optional)
    """
    client = get_supabase_client()

    record = {
        "zone":               zone,
        "decision":           decision,
        "current_moisture":   current_moisture,
        "predicted_moisture": predicted_moisture,
        "rl_action":          rl_action,
        "human_override":     human_override,
    }

    client.table("irrigation_feedback").insert(record).execute()