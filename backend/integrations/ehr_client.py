import httpx
from typing import Optional


async def get_patient_appointments(ehr_url: str, patient_id: str) -> list[dict]:
    async with httpx.AsyncClient(timeout=5) as client:
        try:
            r = await client.get(f"{ehr_url}/appointments", params={"patient_id": patient_id})
            r.raise_for_status()
            return r.json().get("appointments", [])
        except Exception:
            return []


async def get_available_slots(
    ehr_url: str,
    specialty: str,
    date_from: Optional[str] = None,
    date_to: Optional[str] = None,
) -> dict:
    params = {"specialty": specialty}
    if date_from:
        params["date_from"] = date_from
    if date_to:
        params["date_to"] = date_to

    async with httpx.AsyncClient(timeout=5) as client:
        try:
            r = await client.get(f"{ehr_url}/slots", params=params)
            r.raise_for_status()
            return r.json()
        except Exception as e:
            return {"error": str(e), "slots": []}


async def book_appointment(ehr_url: str, payload: dict) -> dict:
    async with httpx.AsyncClient(timeout=5) as client:
        try:
            r = await client.post(f"{ehr_url}/appointments", json=payload)
            r.raise_for_status()
            return r.json()
        except Exception as e:
            return {"success": False, "error": str(e)}


async def verify_insurance(ehr_url: str, payload: dict) -> dict:
    async with httpx.AsyncClient(timeout=5) as client:
        try:
            r = await client.post(f"{ehr_url}/insurance/verify", json=payload)
            r.raise_for_status()
            return r.json()
        except Exception as e:
            return {"eligible": False, "error": str(e)}


async def get_providers(ehr_url: str, specialty: Optional[str] = None) -> list[dict]:
    params = {}
    if specialty:
        params["specialty"] = specialty
    async with httpx.AsyncClient(timeout=5) as client:
        try:
            r = await client.get(f"{ehr_url}/providers", params=params)
            r.raise_for_status()
            return r.json().get("providers", [])
        except Exception:
            return []
