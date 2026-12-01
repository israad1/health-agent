"""
Supabase table definitions (SQL migration) and Python dataclasses.
Run backend/db/migrate.sql against your Supabase project to create tables.
"""
from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional


@dataclass
class Patient:
    id: str
    phone_number: str
    name: str
    dob: str
    insurance_provider: Optional[str] = None
    insurance_member_id: Optional[str] = None
    preferences: Optional[dict] = field(default_factory=dict)
    interaction_count: int = 0
    last_interaction_at: Optional[datetime] = None
    created_at: Optional[datetime] = None


@dataclass
class Interaction:
    id: str
    patient_id: str
    call_sid: str
    transcript: list[dict]
    intent: Optional[str] = None
    outcome: Optional[str] = None
    specialty: Optional[str] = None
    duration_seconds: Optional[int] = None
    appointment_booked: bool = False
    started_at: Optional[datetime] = None
    ended_at: Optional[datetime] = None
