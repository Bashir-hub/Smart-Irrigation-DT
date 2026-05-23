"""
routers/valves.py

Valve control endpoints.
Called by mobile app after human approval.
Forwards commands to ESP32 HTTP server.
"""

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Literal

from services.valve_service import (
    send_valve_command,
    close_all_valves,
    get_esp32_status,
)

router = APIRouter(prefix="/api/valves", tags=["Valves"])


class ValveCommandRequest(BaseModel):
    zone: int
    action: Literal["open", "close"]
    valve_opening: float = 0.0   # 0.0 to 1.0


@router.post("/command")
async def valve_command(request: ValveCommandRequest):
    """
    Send a valve command to ESP32.
    Called after human approves irrigation for a zone.
    """
    try:
        result = await send_valve_command(
            zone=request.zone,
            action=request.action,
            valve_opening=request.valve_opening,
        )
        return {"status": "ok", "esp32_response": result}
    except Exception as e:
        raise HTTPException(
            status_code=503,
            detail=f"Failed to reach ESP32: {str(e)}"
        )


@router.post("/close-all")
async def close_all():
    """Emergency close all valves."""
    try:
        result = await close_all_valves()
        return {"status": "ok", "esp32_response": result}
    except Exception as e:
        raise HTTPException(
            status_code=503,
            detail=f"Failed to reach ESP32: {str(e)}"
        )


@router.get("/status")
async def valve_status():
    """Get current valve states from ESP32."""
    try:
        result = await get_esp32_status()
        return {"status": "ok", "valves": result}
    except Exception as e:
        raise HTTPException(
            status_code=503,
            detail=f"Failed to reach ESP32: {str(e)}"
        )
