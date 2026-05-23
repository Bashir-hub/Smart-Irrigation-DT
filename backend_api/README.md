# 🌱 Digital Twin Smart Irrigation — Backend API

FastAPI backend that connects Supabase sensor data with LSTM prediction
and SAC Reinforcement Learning for zone-wise irrigation decisions.

---

## Architecture

```
ESP32 Sensors
     ↓
Supabase (garden_soil_Moisture_data)
     ↓
Backend API  ← this service
     ├── LSTM  → predicts next soil moisture (4 zones)
     └── SAC   → decides valve opening level per zone
          ↓
     Mobile App (React Native / Expo)
          ↓
     Human: APPROVE / REJECT per zone
          ↓
     Valve command issued + feedback logged
```

---

## Setup

### 1. Create virtual environment
```bash
cd backend_api
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
```

### 2. Install dependencies
```bash
pip install -r requirements.txt
```

### 3. Configure environment
```bash
cp .env.example .env
# Edit .env and fill in your Supabase URL and key
```

### 4. Run the server
```bash
uvicorn main:app --reload --port 8000 --host 0.0.0.0
npx expo start --clear --reset-cache
```

### 5. Open API docs
```
http://localhost:8000/docs
```

---

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/health` | System health check |
| GET | `/api/sensors/latest` | Latest raw sensor reading |
| GET | `/api/irrigation/decision` | Full pipeline: LSTM → SAC → zone decisions |
| POST | `/api/feedback/submit` | Log human approve/reject (no valve command) |
| POST | `/api/feedback/approve-and-irrigate` | Log feedback + issue valve commands |

---

## Supabase Tables Required

### `garden_soil_Moisture_data` (already exists)
| Column | Type |
|--------|------|
| zone_1_moisture | float |
| zone_2_moisture | float |
| zone_3_moisture | float |
| zone_4_moisture | float |
| temperature | float |
| humidity | float |
| dew_point | float |
| created_at | timestamp |

### `irrigation_feedback` (create this)
```sql
create table irrigation_feedback (
  id bigserial primary key,
  created_at timestamptz default now(),
  zone int not null,
  decision text not null,          -- 'approved' | 'rejected'
  current_moisture float,
  predicted_moisture float,
  rl_action float,
  human_override float
);
```

---

## Project Structure

```
backend_api/
├── main.py                  # FastAPI app + startup
├── config.py                # All settings from .env
├── requirements.txt
├── .env.example
│
├── core/
│   └── model_loader.py      # Singleton: loads LSTM + SAC + scalers
│
├── routers/
│   ├── sensor_data.py       # GET /api/sensors/latest
│   ├── irrigation.py        # GET /api/irrigation/decision
│   └── feedback.py          # POST /api/feedback/*
│
├── services/
│   ├── supabase_service.py  # Supabase queries
│   ├── lstm_service.py      # LSTM pipeline
│   └── rl_service.py        # SAC inference + zone formatting
│
└── models/
    └── schemas.py           # Pydantic request/response models
```

---

## Next Steps

- [ ] Add Supabase URL + Key to `.env`
- [ ] Create `irrigation_feedback` table in Supabase
- [ ] Test `/health` endpoint
- [ ] Test `/api/irrigation/decision` end-to-end
- [ ] Implement `services/valve_service.py` for ESP32 valve control
- [ ] Build React Native mobile app
