"""
config.py

Centralised configuration loaded from .env
All settings consumed from here — never hardcode paths elsewhere.
"""

import os
from pathlib import Path
from dotenv import load_dotenv

# Load .env from backend_api directory
# explicit path to .env
from pathlib import Path
load_dotenv(Path(__file__).resolve().parent / ".env")

# ─────────────────────────────────────────
# Project root (one level above backend_api)
# ─────────────────────────────────────────
BASE_DIR = Path(__file__).resolve().parent.parent

# ─────────────────────────────────────────
# Supabase
# ─────────────────────────────────────────
SUPABASE_URL: str = os.getenv("SUPABASE_URL", "")
SUPABASE_KEY: str = os.getenv("SUPABASE_KEY", "")
SUPABASE_TABLE: str = os.getenv("SUPABASE_TABLE", "garden_sensor_readings")
ESP32_IP:   str = os.getenv("ESP32_IP", "10.95.25.28")
ESP32_PORT: int = int(os.getenv("ESP32_PORT", 80))

GMAIL_SENDER:       str = os.getenv("GMAIL_SENDER", "")
GMAIL_APP_PASSWORD: str = os.getenv("GMAIL_APP_PASSWORD", "")
GMAIL_RECEIVER:     str = os.getenv("GMAIL_RECEIVER", "")

# ─────────────────────────────────────────
# Model paths  (absolute, resolved from BASE_DIR)
# ─────────────────────────────────────────
LSTM_MODEL_PATH: Path = BASE_DIR / os.getenv(
    "LSTM_MODEL_PATH", "models/lstm_soil_predictor.keras"
)
SAC_MODEL_PATH: Path = BASE_DIR / os.getenv(
    "SAC_MODEL_PATH", "models/final_sac_irrigation_agent.zip"
)
SCALERS_DIR: Path = BASE_DIR / os.getenv("SCALERS_DIR", "data/scalers")

# ─────────────────────────────────────────
# LSTM / RL constants  (must match training)
# ─────────────────────────────────────────
LOOKBACK: int = 24          # timesteps fed to LSTM
NUM_FEATURES: int = 7       # zone1-4 moisture + temp + hum + dew
NUM_ZONES: int = 4          # irrigation zones
TARGET_MOISTURE: float = 0.35  # desired scaled moisture level

# Column order MUST match what the scaler was fitted on
FEATURE_COLUMNS: list[str] = [
    "zone_1_moisture",
    "zone_2_moisture",
    "zone_3_moisture",
    "zone_4_moisture",
    "air_temperature",   # ← confirmed from scaler
    "humidity",
    "dew_point",
]

TARGET_COLUMNS: list[str] = [
    "zone_1_moisture",
    "zone_2_moisture",
    "zone_3_moisture",
    "zone_4_moisture",
]

# ─────────────────────────────────────────
# App
# ─────────────────────────────────────────
APP_ENV: str = os.getenv("APP_ENV", "development")
APP_PORT: int = int(os.getenv("APP_PORT", 8000))
