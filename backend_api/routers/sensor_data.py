"""
routers/sensor_data.py

GET /api/sensors/latest
Returns the most recent single sensor reading from Supabase.
Used by the mobile app dashboard to show current garden state.
"""

from fastapi import APIRouter, HTTPException

from models.schemas import SensorResponse, SensorReading
from services.supabase_service import fetch_single_latest

router = APIRouter(prefix="/api/sensors", tags=["Sensors"])


@router.get("/latest", response_model=SensorResponse)
async def get_latest_sensor_reading():
    """
    Fetch the most recent sensor reading from Supabase.

    Returns raw (unscaled) values for:
    - Zone 1–4 soil moisture
    - Temperature
    - Humidity
    - Dew point
    """
    try:
        raw = fetch_single_latest()
        return SensorResponse(
            status="ok",
            data=SensorReading(**raw)
        )
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except EnvironmentError as e:
        raise HTTPException(status_code=500, detail=str(e))
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to fetch sensor data: {str(e)}"
        )
