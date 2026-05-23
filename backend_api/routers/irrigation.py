"""
routers/irrigation.py

POST /api/irrigation/decision
Runs the full ML pipeline:
  Supabase → LSTM prediction → SAC RL decision → zone summary

GET /api/irrigation/decision
Same as POST but triggers everything automatically (no body needed).
This is what the mobile app calls to get the irrigation recommendation.
"""

import numpy as np
from fastapi import APIRouter, HTTPException

from models.schemas import IrrigationDecisionResponse, ZoneDecision
from services.supabase_service import fetch_latest_readings, fetch_single_latest
from services.lstm_service import run_lstm_prediction
from services.rl_service import run_rl_decision, build_zone_decisions

router = APIRouter(prefix="/api/irrigation", tags=["Irrigation"])


@router.get("/decision", response_model=IrrigationDecisionResponse)
async def get_irrigation_decision():
    """
    Full pipeline endpoint.

    1. Fetch last 24 sensor rows from Supabase
    2. Scale features
    3. Run LSTM → predict next moisture for 4 zones
    4. Run SAC agent → decide valve opening per zone
    5. Return human-readable zone decisions to mobile app

    The mobile app displays this and waits for human approve/reject.
    """

    # ── Step 1: Fetch latest readings ─────────────────────────────────
    try:
        df = fetch_latest_readings(n_rows=24)
    except (ValueError, EnvironmentError) as e:
        raise HTTPException(status_code=503, detail=f"Supabase error: {e}")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Data fetch failed: {e}")

    # ── Step 2: LSTM prediction ────────────────────────────────────────
    try:
        lstm_result = run_lstm_prediction(df)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"LSTM error: {e}")

    # ── Step 3: SAC RL decision ────────────────────────────────────────
    try:
        rl_result = run_rl_decision(
            scaled_prediction=lstm_result["scaled_prediction"],
            scaled_sequence=lstm_result["scaled_sequence"],
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"RL agent error: {e}")

    # ── Step 4: Get current raw moisture for display ───────────────────
    try:
        current_raw = fetch_single_latest()
        current_real = np.array([
            current_raw["zone_1_moisture"],
            current_raw["zone_2_moisture"],
            current_raw["zone_3_moisture"],
            current_raw["zone_4_moisture"],
        ], dtype=np.float32)
    except Exception:
        # Fallback to using LSTM prediction as current if fetch fails
        current_real = lstm_result["real_prediction"]

    # ── Step 5: Build human-readable zone decisions ────────────────────
    zone_decisions = build_zone_decisions(
        actions=rl_result["actions"],
        real_prediction=lstm_result["real_prediction"],
        current_real=current_real,
    )

    # ── Step 6: Build summary message ─────────────────────────────────
    needs_irr_count = sum(z["needs_irrigation"] for z in zone_decisions)
    if needs_irr_count == 0:
        summary = "All zones have adequate moisture. No irrigation needed."
    elif needs_irr_count == 1:
        summary = "1 zone needs irrigation."
    else:
        summary = f"{needs_irr_count} of 4 zones need irrigation."

    return IrrigationDecisionResponse(
        status="ok",
        zones=[ZoneDecision(**z) for z in zone_decisions],
        summary=summary,
    )
