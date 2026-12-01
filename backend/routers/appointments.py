from fastapi import APIRouter, Depends, Query
from supabase import Client
from backend.db.database import get_supabase
from backend.integrations.ehr_client import get_available_slots, get_providers
from backend.config import get_settings

router = APIRouter(prefix="/appointments", tags=["appointments"])


@router.get("/slots")
async def list_slots(
    specialty: str = Query(...),
    date_from: str = Query(default=None),
    date_to: str = Query(default=None),
):
    settings = get_settings()
    return await get_available_slots(settings.ehr_service_url, specialty, date_from, date_to)


@router.get("/providers")
async def list_providers(specialty: str = Query(default=None)):
    settings = get_settings()
    providers = await get_providers(settings.ehr_service_url, specialty)
    return {"providers": providers}
