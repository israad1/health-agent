from typing import Optional
from supabase import Client
from backend.db.models import Patient


def get_patient_by_phone(db: Client, phone: str) -> Optional[Patient]:
    result = db.table("patients").select("*").eq("phone_number", phone).limit(1).execute()
    if not result.data:
        return None
    row = result.data[0]
    return Patient(**row)


def get_patient_by_id(db: Client, patient_id: str) -> Optional[Patient]:
    result = db.table("patients").select("*").eq("id", patient_id).limit(1).execute()
    if not result.data:
        return None
    return Patient(**result.data[0])


def list_patients(db: Client, limit: int = 50, offset: int = 0) -> list[Patient]:
    result = db.table("patients").select("*").order("created_at", desc=True).range(offset, offset + limit - 1).execute()
    return [Patient(**row) for row in result.data]


def create_patient(db: Client, data: dict) -> Patient:
    result = db.table("patients").insert(data).execute()
    return Patient(**result.data[0])


def update_patient(db: Client, patient_id: str, data: dict) -> Patient:
    result = db.table("patients").update(data).eq("id", patient_id).execute()
    return Patient(**result.data[0])


def increment_interaction_count(db: Client, patient_id: str) -> None:
    db.rpc("increment_interaction_count", {"p_id": patient_id}).execute()
