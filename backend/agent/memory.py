from typing import Optional
from supabase import Client
from backend.db.models import Patient, Interaction
from backend.db.patients import get_patient_by_phone, update_patient
from backend.db.interactions import get_patient_interactions
from backend.integrations.ehr_client import get_patient_appointments


async def load_patient_context(db: Client, phone_number: str, ehr_url: str) -> dict:
    """Load all context needed to personalize an agent call."""
    patient = get_patient_by_phone(db, phone_number)
    recent_interactions: list[Interaction] = []
    appointments: list[dict] = []

    if patient:
        recent_interactions = get_patient_interactions(db, patient.id, limit=5)
        appointments = await get_patient_appointments(ehr_url, patient.id)

    return {
        "patient": patient,
        "recent_interactions": recent_interactions,
        "appointments": appointments,
        "is_new_patient": patient is None,
    }


def save_patient_preferences(db: Client, patient_id: str, preferences: dict) -> None:
    update_patient(db, patient_id, {"preferences": preferences})
