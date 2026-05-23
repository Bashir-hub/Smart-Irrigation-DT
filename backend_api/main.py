"""
main.py

FastAPI application entry point.
Digital Twin Smart Irrigation System — Backend API

Run with:
    uvicorn main:app --reload --port 8000 --host 0.0.0.0
"""

from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from config import APP_ENV, APP_PORT, SUPABASE_URL
from core.model_loader import model_loader
from models.schemas import HealthResponse
from routers import sensor_data, irrigation, feedback, valves, email_router




# ─────────────────────────────────────────────────────────────
# Lifespan: load models once at startup
# ─────────────────────────────────────────────────────────────
@asynccontextmanager
async def lifespan(app: FastAPI):
    """Load ML models and scalers on startup."""
    print("🌱  Smart Irrigation Backend starting...")
    model_loader.load_all()
    yield
    print("🛑  Shutting down.")


# ─────────────────────────────────────────────────────────────
# App
# ─────────────────────────────────────────────────────────────
app = FastAPI(
    title="Digital Twin Smart Irrigation API",
    description=(
        "Backend API for the Smart Irrigation Digital Twin System. "
        "Integrates Supabase sensor data with LSTM prediction and "
        "SAC Reinforcement Learning for zone-wise irrigation decisions."
    ),
    version="1.0.0",
    lifespan=lifespan,
)

# ─────────────────────────────────────────────────────────────
# CORS  (allow React Native / Expo to call the API)
# ─────────────────────────────────────────────────────────────
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],   # tighten this in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ─────────────────────────────────────────────────────────────
# Routers
# ─────────────────────────────────────────────────────────────
app.include_router(sensor_data.router)
app.include_router(irrigation.router)
app.include_router(feedback.router)
app.include_router(valves.router) 
app.include_router(email_router.router)


# ─────────────────────────────────────────────────────────────
# Health check
# ─────────────────────────────────────────────────────────────
@app.get("/health", response_model=HealthResponse, tags=["System"])
async def health_check():
    """
    Returns system health status.
    Mobile app can call this on launch to confirm API is ready.
    """
    return HealthResponse(
        status="ok" if model_loader._loaded else "models_not_loaded",
        lstm_loaded=hasattr(model_loader, "lstm"),
        sac_loaded=hasattr(model_loader, "sac"),
        scalers_loaded=hasattr(model_loader, "feature_scaler"),
        supabase_url_set=bool(SUPABASE_URL),
    )


@app.get("/", tags=["System"])
async def root():
    return {
        "project": "Digital Twin Smart Irrigation System",
        "status": "running",
        "environment": APP_ENV,
        "docs": "/docs",
    }
