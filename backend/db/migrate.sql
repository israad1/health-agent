-- HealthAgent Database Schema
-- Run this in your Supabase SQL editor

CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

CREATE TABLE IF NOT EXISTS patients (
  id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
  phone_number TEXT UNIQUE NOT NULL,
  name TEXT NOT NULL,
  dob TEXT NOT NULL,
  insurance_provider TEXT,
  insurance_member_id TEXT,
  preferences JSONB DEFAULT '{}',
  interaction_count INTEGER DEFAULT 0,
  last_interaction_at TIMESTAMPTZ,
  created_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS interactions (
  id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
  patient_id UUID REFERENCES patients(id) ON DELETE SET NULL,
  call_sid TEXT NOT NULL,
  transcript JSONB DEFAULT '[]',
  intent TEXT,
  outcome TEXT,
  specialty TEXT,
  duration_seconds INTEGER,
  appointment_booked BOOLEAN DEFAULT FALSE,
  started_at TIMESTAMPTZ DEFAULT NOW(),
  ended_at TIMESTAMPTZ
);

CREATE INDEX IF NOT EXISTS idx_patients_phone ON patients(phone_number);
CREATE INDEX IF NOT EXISTS idx_interactions_patient ON interactions(patient_id);
CREATE INDEX IF NOT EXISTS idx_interactions_started ON interactions(started_at DESC);

-- Function to atomically increment interaction count and update last_interaction_at
CREATE OR REPLACE FUNCTION increment_interaction_count(p_id UUID)
RETURNS VOID AS $$
BEGIN
  UPDATE patients
  SET interaction_count = interaction_count + 1,
      last_interaction_at = NOW()
  WHERE id = p_id;
END;
$$ LANGUAGE plpgsql;

-- Seed 10 realistic patients
INSERT INTO patients (phone_number, name, dob, insurance_provider, insurance_member_id, preferences, interaction_count)
VALUES
  ('+15551001001', 'Sarah Mitchell', '1985-03-12', 'Aetna', 'AET123456789', '{"preferred_time": "morning", "contact_method": "call"}', 4),
  ('+15551001002', 'Robert Chen', '1972-07-28', 'Blue Cross Blue Shield', 'BCBS987654321', '{"preferred_time": "afternoon"}', 2),
  ('+15551001003', 'Maria Gonzalez', '1990-11-05', 'Cigna', 'CIG456789012', '{}', 1),
  ('+15551001004', 'James Thompson', '1965-09-17', 'UnitedHealthcare', 'UHC789012345', '{"preferred_time": "morning", "preferred_provider": "prov-001"}', 7),
  ('+15551001005', 'Emily Johnson', '1998-02-23', 'Humana', 'HUM234567890', '{}', 1),
  ('+15551001006', 'David Kim', '1955-06-14', 'Medicare', 'MED567890123', '{"contact_method": "call", "preferred_time": "morning"}', 12),
  ('+15551001007', 'Linda Okafor', '1980-12-30', 'Aetna', 'AET345678901', '{}', 3),
  ('+15551001008', 'Carlos Mendez', '1943-04-08', 'Medicaid', 'MCD678901234', '{"preferred_time": "afternoon"}', 5),
  ('+15551001009', 'Jennifer Walsh', '1975-08-19', 'Blue Cross Blue Shield', 'BCBS012345678', '{}', 2),
  ('+15551001010', 'Michael Park', '1988-01-27', 'Cigna', 'CIG890123456', '{"preferred_time": "evening"}', 1)
ON CONFLICT (phone_number) DO NOTHING;
