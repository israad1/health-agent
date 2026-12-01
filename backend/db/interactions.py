from typing import Optional
from supabase import Client
from backend.db.models import Interaction


def create_interaction(db: Client, data: dict) -> Interaction:
    result = db.table("interactions").insert(data).execute()
    return Interaction(**result.data[0])


def update_interaction(db: Client, interaction_id: str, data: dict) -> Interaction:
    result = db.table("interactions").update(data).eq("id", interaction_id).execute()
    return Interaction(**result.data[0])


def get_patient_interactions(db: Client, patient_id: str, limit: int = 5) -> list[Interaction]:
    result = (
        db.table("interactions")
        .select("*")
        .eq("patient_id", patient_id)
        .order("started_at", desc=True)
        .limit(limit)
        .execute()
    )
    return [Interaction(**row) for row in result.data]


def get_recent_interactions(db: Client, limit: int = 20) -> list[dict]:
    result = (
        db.table("interactions")
        .select("*, patients(name, phone_number)")
        .order("started_at", desc=True)
        .limit(limit)
        .execute()
    )
    return result.data


def get_analytics(db: Client) -> dict:
    total = db.table("interactions").select("id", count="exact").execute()
    booked = db.table("interactions").select("id", count="exact").eq("appointment_booked", True).execute()
    by_specialty = (
        db.table("interactions")
        .select("specialty")
        .not_.is_("specialty", "null")
        .execute()
    )
    specialty_counts: dict[str, int] = {}
    for row in by_specialty.data:
        s = row["specialty"]
        specialty_counts[s] = specialty_counts.get(s, 0) + 1

    return {
        "total_calls": total.count or 0,
        "appointments_booked": booked.count or 0,
        "by_specialty": specialty_counts,
    }
