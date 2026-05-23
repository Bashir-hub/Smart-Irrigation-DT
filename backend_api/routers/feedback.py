"""
routers/feedback.py

POST /api/feedback/submit
Receives human approve/reject decisions from the mobile app.
Logs them to Supabase for offline RL retraining.

POST /api/feedback/approve-and-irrigate
Approves zones AND issues valve commands in one call.
"""

from fastapi import APIRouter, HTTPException

from models.schemas import (
    FeedbackRequest,
    FeedbackResponse,
    ValveCommand,
    ValveCommandResponse,
)
from services.supabase_service import log_irrigation_feedback

router = APIRouter(prefix="/api/feedback", tags=["Feedback"])


@router.post("/submit", response_model=FeedbackResponse)
async def submit_feedback(request: FeedbackRequest):
    """
    Log human approve/reject decisions for all zones.

    Called by the mobile app after the user reviews
    the RL irrigation recommendations.

    Each zone feedback includes:
    - decision: "approved" or "rejected"
    - current_moisture, predicted_moisture
    - rl_action (SAC valve level)
    - human_override (optional manual valve level)
    """
    logged = 0

    for zone_fb in request.zones:
        try:
            log_irrigation_feedback(
                zone=zone_fb.zone,
                decision=zone_fb.decision,
                current_moisture=zone_fb.current_moisture,
                predicted_moisture=zone_fb.predicted_moisture,
                rl_action=zone_fb.rl_action,
                human_override=zone_fb.human_override,
            )
            logged += 1
        except Exception as e:
            # Log warning but don't fail the whole request
            print(f"⚠️  Failed to log feedback for zone {zone_fb.zone}: {e}")

    return FeedbackResponse(status="ok", logged=logged)


@router.post("/approve-and-irrigate", response_model=ValveCommandResponse)
async def approve_and_irrigate(request: FeedbackRequest):
    """
    Combined endpoint:
    1. Log feedback to Supabase
    2. Issue valve open commands for approved zones
    3. Issue valve close commands for rejected zones

    This is the endpoint called when user presses
    APPROVE / REJECT on the mobile app.

    NOTE: Actual valve hardware control (MQTT/HTTP to ESP32)
    should be implemented in services/valve_service.py
    once your hardware control protocol is confirmed.
    """
    commands = []
    logged = 0

    for zone_fb in request.zones:
        # Log to Supabase
        try:
            log_irrigation_feedback(
                zone=zone_fb.zone,
                decision=zone_fb.decision,
                current_moisture=zone_fb.current_moisture,
                predicted_moisture=zone_fb.predicted_moisture,
                rl_action=zone_fb.rl_action,
                human_override=zone_fb.human_override,
            )
            logged += 1
        except Exception as e:
            print(f"⚠️  Failed to log feedback for zone {zone_fb.zone}: {e}")

        # Build valve command
        if zone_fb.decision == "approved":
            # Use human override level if provided, else use RL action
            valve_level = zone_fb.human_override or zone_fb.rl_action
            commands.append(
                ValveCommand(
                    zone=zone_fb.zone,
                    valve_opening=valve_level,
                    action="open",
                )
            )
        else:
            # Rejected → close valve
            commands.append(
                ValveCommand(
                    zone=zone_fb.zone,
                    valve_opening=0.0,
                    action="close",
                )
            )

    # ── TODO: Send commands to ESP32 via MQTT or HTTP ──────────────────
    # When you implement hardware control, call:
    # await valve_service.send_commands(commands)
    # For now commands are returned to the mobile app which
    # can display confirmation of what was sent.

    return ValveCommandResponse(
        status="ok",
        commands_issued=commands,
    )
