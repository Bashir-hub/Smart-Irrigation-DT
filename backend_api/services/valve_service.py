"""
services/valve_service.py

Sends valve open/close commands to ESP32 HTTP server.
Called after human approves irrigation in the mobile app.

ESP32 HTTP Server endpoints:
  GET  http://ESP32_IP/status       → current valve states
  POST http://ESP32_IP/valve        → open/close specific zone
  POST http://ESP32_IP/valve/all    → close all valves
"""

import httpx
from config import ESP32_IP, ESP32_PORT


def get_esp32_url(path: str) -> str:
    return f"http://{ESP32_IP}:{ESP32_PORT}{path}"


async def send_valve_command(
    zone: int,
    action: str,          # "open" | "close"
    valve_opening: float, # 0.0 to 1.0
) -> dict:
    """
    Send a valve command to the ESP32.

    Parameters
    ----------
    zone          : zone number 1–4
    action        : "open" or "close"
    valve_opening : 0.0–1.0 (from SAC agent output)

    Returns
    -------
    dict with ESP32 response
    """
    payload = {
        "zone":          zone,
        "action":        action,
        "valve_opening": valve_opening,
    }

    async with httpx.AsyncClient(timeout=10.0) as client:
        response = await client.post(
            get_esp32_url("/valve"),
            json=payload,
        )
        response.raise_for_status()
        return response.json()


async def close_all_valves() -> dict:
    """Emergency close all valves."""
    async with httpx.AsyncClient(timeout=10.0) as client:
        response = await client.post(
            get_esp32_url("/valve/all"),
            json={"action": "close"},
        )
        response.raise_for_status()
        return response.json()


async def get_esp32_status() -> dict:
    """Get current valve states from ESP32."""
    async with httpx.AsyncClient(timeout=10.0) as client:
        response = await client.get(get_esp32_url("/status"))
        response.raise_for_status()
        return response.json()
