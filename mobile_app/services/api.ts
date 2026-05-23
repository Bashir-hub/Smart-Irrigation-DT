// services/api.ts
// All backend API calls for Smart Irrigation Digital Twin

import axios from 'axios';

// ── Update this to your PC's IP address ──────────────────────
export const API_BASE_URL = 'http://10.93.200.222:8000';

const api = axios.create({
  baseURL: API_BASE_URL,
  timeout: 15000,
  headers: { 'Content-Type': 'application/json' },
});

// ─────────────────────────────────────────────────────────────
// Types
// ─────────────────────────────────────────────────────────────

export interface SensorReading {
  zone_1_moisture: number;
  zone_2_moisture: number;
  zone_3_moisture: number;
  zone_4_moisture: number;
  air_temperature: number;
  humidity: number;
  dew_point: number;
}

export interface ZoneDecision {
  zone: number;
  current_moisture_pct: number;
  predicted_moisture_pct: number;
  target_moisture_pct: number;
  needs_irrigation: boolean;
  valve_opening_pct: number;
  moisture_deficit_pct: number;
  status: 'DRY' | 'OK' | 'WET';
}

export interface IrrigationDecision {
  status: string;
  zones: ZoneDecision[];
  summary: string;
}

export interface ZoneFeedback {
  zone: number;
  decision: 'approved' | 'rejected';
  current_moisture: number;
  predicted_moisture: number;
  rl_action: number;
  human_override?: number;
}

export interface ValveCommand {
  zone: number;
  valve_opening: number;
  action: 'open' | 'close';
}

export interface FeedbackResponse {
  status: string;
  commands_issued: ValveCommand[];
}

// ─────────────────────────────────────────────────────────────
// API calls
// ─────────────────────────────────────────────────────────────

export const checkHealth = async () => {
  const res = await api.get('/health');
  return res.data;
};

export const fetchSensorData = async (): Promise<SensorReading> => {
  const res = await api.get('/api/sensors/latest');
  return res.data.data;
};

export const fetchIrrigationDecision = async (): Promise<IrrigationDecision> => {
  const res = await api.get('/api/irrigation/decision');
  return res.data;
};

export const submitFeedback = async (
  zones: ZoneFeedback[]
): Promise<FeedbackResponse> => {
  const res = await api.post('/api/feedback/approve-and-irrigate', { zones });
  return res.data;
};
