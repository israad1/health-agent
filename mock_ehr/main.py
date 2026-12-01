"""
Mock EHR Service — FHIR-lite REST API
Simulates a real healthcare backend with providers, slots, appointments, and insurance.
"""
import json
import uuid
from pathlib import Path
from datetime import date, timedelta, datetime
from typing import Optional
from fastapi import FastAPI, Query, HTTPException
from pydantic import BaseModel

app = FastAPI(title="Mock EHR Service", version="1.0.0")

KNOWN_PAYERS = {
    "aetna": {"name": "Aetna", "copay": 30, "deductible": 1500},
    "bcbs": {"name": "Blue Cross Blue Shield", "copay": 25, "deductible": 2000},
    "cigna": {"name": "Cigna", "copay": 35, "deductible": 1000},
    "unitedhealth": {"name": "UnitedHealthcare", "copay": 40, "deductible": 2500},
    "humana": {"name": "Humana", "copay": 20, "deductible": 1200},
    "medicare": {"name": "Medicare", "copay": 0, "deductible": 240},
    "medicaid": {"name": "Medicaid", "copay": 0, "deductible": 0},
}


def _verify_coverage(insurance_provider: str, member_id: str, patient_dob: str) -> dict:
    normalized = insurance_provider.lower().replace(" ", "").replace("-", "")
    payer = KNOWN_PAYERS.get(normalized)

    if not payer:
        return {
            "eligible": False,
            "reason": f"Payer '{insurance_provider}' not in network",
        }

    if not member_id or len(member_id) < 6:
        return {"eligible": False, "reason": "Invalid member ID format"}

    return {
        "eligible": True,
        "payer_name": payer["name"],
        "copay": payer["copay"],
        "deductible_remaining": payer["deductible"],
        "in_network": True,
        "plan_type": "PPO",
    }

DATA_DIR = Path(__file__).parent / "data"

with open(DATA_DIR / "providers.json") as f:
    PROVIDERS: list[dict] = json.load(f)

with open(DATA_DIR / "protocols.json") as f:
    PROTOCOLS: dict = json.load(f)

# In-memory appointment store
APPOINTMENTS: dict[str, dict] = {}

TIMES = ["08:00", "09:00", "10:00", "11:00", "13:00", "14:00", "15:00", "16:00"]


def _generate_slots(provider: dict, date_from: str, date_to: str) -> list[dict]:
    slots = []
    start = date.fromisoformat(date_from)
    end = date.fromisoformat(date_to)
    current = start
    while current <= end:
        if current.weekday() < 5:  # weekdays only
            for i, t in enumerate(TIMES):
                slot_id = f"{provider['id']}-{current.isoformat()}-{i}"
                booked = any(
                    a["slot_id"] == slot_id
                    for a in APPOINTMENTS.values()
                    if a["status"] == "confirmed"
                )
                if not booked:
                    slots.append({
                        "slot_id": slot_id,
                        "provider_id": provider["id"],
                        "provider_name": provider["name"],
                        "specialty": provider["specialty"],
                        "date": current.isoformat(),
                        "time": t,
                        "available": True,
                    })
        current += timedelta(days=1)
    return slots


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/providers")
def list_providers(specialty: Optional[str] = Query(default=None)):
    providers = PROVIDERS
    if specialty:
        providers = [p for p in providers if p["specialty"] == specialty.lower()]
    return {"providers": providers, "total": len(providers)}


@app.get("/providers/{provider_id}")
def get_provider(provider_id: str):
    provider = next((p for p in PROVIDERS if p["id"] == provider_id), None)
    if not provider:
        raise HTTPException(status_code=404, detail="Provider not found")
    return provider


@app.get("/slots")
def get_slots(
    specialty: str = Query(...),
    date_from: Optional[str] = Query(default=None),
    date_to: Optional[str] = Query(default=None),
    provider_id: Optional[str] = Query(default=None),
):
    today = date.today()
    df = date_from or (today + timedelta(days=1)).isoformat()
    dt = date_to or (today + timedelta(days=14)).isoformat()

    relevant_providers = [
        p for p in PROVIDERS
        if p["specialty"] == specialty.lower()
        and p["accepting_new"]
        and (provider_id is None or p["id"] == provider_id)
    ]

    all_slots = []
    for provider in relevant_providers:
        all_slots.extend(_generate_slots(provider, df, dt))

    return {"slots": all_slots[:20], "total": len(all_slots)}


class AppointmentRequest(BaseModel):
    patient_id: str
    provider_id: str
    slot_id: str
    specialty: str
    chief_complaint: Optional[str] = None


@app.post("/appointments")
def book_appointment(body: AppointmentRequest):
    provider = next((p for p in PROVIDERS if p["id"] == body.provider_id), None)
    if not provider:
        raise HTTPException(status_code=404, detail="Provider not found")

    existing = next(
        (a for a in APPOINTMENTS.values() if a["slot_id"] == body.slot_id and a["status"] == "confirmed"),
        None,
    )
    if existing:
        raise HTTPException(status_code=409, detail="Slot already booked")

    parts = body.slot_id.split("-")
    appt_date = parts[1] if len(parts) > 1 else "unknown"
    time_idx = int(parts[-1]) if parts[-1].isdigit() else 0
    appt_time = TIMES[time_idx] if time_idx < len(TIMES) else "09:00"

    appt_id = str(uuid.uuid4())
    appointment = {
        "appointment_id": appt_id,
        "patient_id": body.patient_id,
        "provider_id": body.provider_id,
        "provider_name": provider["name"],
        "specialty": body.specialty,
        "slot_id": body.slot_id,
        "date": appt_date,
        "time": appt_time,
        "chief_complaint": body.chief_complaint,
        "status": "confirmed",
        "created_at": datetime.utcnow().isoformat(),
    }
    APPOINTMENTS[appt_id] = appointment

    return {"success": True, "appointment": appointment}


@app.get("/appointments")
def list_appointments(patient_id: Optional[str] = Query(default=None)):
    appts = list(APPOINTMENTS.values())
    if patient_id:
        appts = [a for a in appts if a["patient_id"] == patient_id]
    return {"appointments": appts}


@app.get("/appointments/{appointment_id}")
def get_appointment(appointment_id: str):
    appt = APPOINTMENTS.get(appointment_id)
    if not appt:
        raise HTTPException(status_code=404, detail="Appointment not found")
    return appt


class InsuranceVerifyRequest(BaseModel):
    insurance_provider: str
    member_id: str
    patient_dob: Optional[str] = None


@app.post("/insurance/verify")
def verify_insurance(body: InsuranceVerifyRequest):
    result = _verify_coverage(body.insurance_provider, body.member_id, body.patient_dob or "")
    return result


@app.get("/protocols/{specialty}")
def get_protocol(specialty: str):
    protocol = PROTOCOLS.get(specialty.lower())
    if not protocol:
        raise HTTPException(status_code=404, detail="No protocol for this specialty")
    return {"specialty": specialty, "protocol": protocol}
