"""
models/schemas.py

All Pydantic request and response schemas.
These define what the API sends/receives — used by FastAPI for
automatic validation and OpenAPI docs generation.
"""

from pydantic import BaseModel, Field
from typing import Literal


# ─────────────────────────────────────────────────────────────
# Sensor Data
# ─────────────────────────────────────────────────────────────

class SensorReading(BaseModel):
    """Raw sensor values from Supabase (unscaled)."""
    zone_1_moisture: float
    zone_2_moisture: float
    zone_3_moisture: float
    zone_4_moisture: float
    air_temperature: float
    humidity: float
    dew_point: float


class SensorResponse(BaseModel):
    """Response for latest sensor readings endpoint."""
    status: str = "ok"
    data: SensorReading


# ─────────────────────────────────────────────────────────────
# Zone Decision (from RL agent)
# ─────────────────────────────────────────────────────────────

class ZoneDecision(BaseModel):
    """RL agent decision for a single irrigation zone."""
    zone: int = Field(..., ge=1, le=4)
    current_moisture_pct: float
    predicted_moisture_pct: float
    target_moisture_pct: float
    needs_irrigation: bool
    valve_opening_pct: float = Field(..., ge=0.0, le=100.0)
    moisture_deficit_pct: float
    status: Literal["DRY", "OK", "WET"]


# ─────────────────────────────────────────────────────────────
# Irrigation Decision Response (full pipeline output)
# ─────────────────────────────────────────────────────────────

class IrrigationDecisionResponse(BaseModel):
    """
    Full response from /api/irrigation/decision endpoint.
    Sent to the mobile app for human review.
    """
    status: str = "ok"
    zones: list[ZoneDecision]
    summary: str   # e.g. "2 of 4 zones need irrigation"


# ─────────────────────────────────────────────────────────────
# Human Feedback (Approve / Reject per zone)
# ─────────────────────────────────────────────────────────────

class ZoneFeedback(BaseModel):
    """Human approval or rejection for a single zone."""
    zone: int = Field(..., ge=1, le=4)
    decision: Literal["approved", "rejected"]
    current_moisture: float
    predicted_moisture: float
    rl_action: float = Field(..., ge=0.0, le=1.0)
    human_override: float | None = Field(
        default=None,
        ge=0.0,
        le=1.0,
        description="Manual valve level if human overrides (optional)"
    )


class FeedbackRequest(BaseModel):
    """Batch feedback for all zones submitted at once from mobile app."""
    zones: list[ZoneFeedback]


class FeedbackResponse(BaseModel):
    """Confirmation that feedback was logged."""
    status: str = "ok"
    logged: int   # number of zone feedbacks saved


# ─────────────────────────────────────────────────────────────
# Valve Command (sent to IoT / ESP32)
# ─────────────────────────────────────────────────────────────

class ValveCommand(BaseModel):
    """Command issued to physical valve after human approval."""
    zone: int = Field(..., ge=1, le=4)
    valve_opening: float = Field(..., ge=0.0, le=1.0)
    action: Literal["open", "close"]


class ValveCommandResponse(BaseModel):
    """Response after issuing valve command."""
    status: str = "ok"
    commands_issued: list[ValveCommand]


# ─────────────────────────────────────────────────────────────
# Health Check
# ─────────────────────────────────────────────────────────────

class HealthResponse(BaseModel):
    status: str
    lstm_loaded: bool
    sac_loaded: bool
    scalers_loaded: bool
    supabase_url_set: bool
