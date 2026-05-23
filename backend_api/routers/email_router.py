"""
routers/email_router.py

Email notification endpoints.
- POST /api/email/test        → send a test email
- POST /api/email/daily       → trigger daily summary manually
"""

from fastapi import APIRouter, HTTPException
from services.email_service import send_email, send_daily_summary
from services.supabase_service import fetch_single_latest
from services.lstm_service import run_lstm_prediction
from services.rl_service import run_rl_decision, build_zone_decisions
from services.supabase_service import fetch_latest_readings
from config import GMAIL_RECEIVER
import numpy as np

router = APIRouter(prefix="/api/email", tags=["Email"])


@router.post("/test")
async def send_test_email():
    """
    Send a test email to confirm Gmail SMTP is configured correctly.
    """
    success = send_email(
        subject="✅ Smart Irrigation — Email Test",
        html_body="""
        <html>
        <body style="background:#0A0F0D;padding:20px;font-family:Arial;">
            <div style="background:#111A15;border-radius:12px;padding:24px;
                        border-left:4px solid #2ECC71;max-width:500px;margin:0 auto;">
                <h2 style="color:#2ECC71;margin:0 0 12px;">✅ Email Working!</h2>
                <p style="color:#F0FFF4;margin:0 0 8px;">
                    Your Smart Irrigation Digital Twin email notifications
                    are configured correctly.
                </p>
                <p style="color:#7FA98A;font-size:13px;margin:0;">
                    You will receive alerts for dry zones, irrigation approvals,
                    rejections and daily garden status reports.
                </p>
            </div>
        </body>
        </html>
        """
    )

    if success:
        return {"status": "ok", "message": f"Test email sent to {GMAIL_RECEIVER}"}
    else:
        raise HTTPException(
            status_code=500,
            detail="Failed to send email. Check GMAIL_SENDER and GMAIL_APP_PASSWORD in .env"
        )


@router.post("/daily")
async def trigger_daily_summary():
    """
    Manually trigger daily garden status summary email.
    In production this would be called by a scheduler.
    """
    try:
        # Fetch latest sensor data
        sensor = fetch_single_latest()

        # Run full pipeline
        df = fetch_latest_readings()
        lstm_result = run_lstm_prediction(df)
        rl_result = run_rl_decision(
            scaled_prediction=lstm_result["scaled_prediction"],
            scaled_sequence=lstm_result["scaled_sequence"],
        )

        current_real = np.array([
            sensor["zone_1_moisture"],
            sensor["zone_2_moisture"],
            sensor["zone_3_moisture"],
            sensor["zone_4_moisture"],
        ], dtype=np.float32) / 100.0

        zone_decisions = build_zone_decisions(
            actions=rl_result["actions"],
            real_prediction=lstm_result["real_prediction"],
            current_real=current_real,
        )

        # Send daily summary
        success = send_daily_summary(
            zones=zone_decisions,
            sensor=sensor,
        )

        if success:
            return {"status": "ok", "message": "Daily summary email sent"}
        else:
            raise HTTPException(status_code=500, detail="Failed to send email")

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
