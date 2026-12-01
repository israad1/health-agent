from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
from typing import Optional
from supabase import Client
from backend.db.database import get_supabase
from backend.db import patients as patient_db
from backend.db.interactions import get_patient_interactions

router = APIRouter(prefix="/patients", tags=["patients"])


class CreatePatientRequest(BaseModel):
    phone_number: str
    name: str
    dob: str
    insurance_provider: Optional[str] = None
    insurance_member_id: Optional[str] = None
    preferences: Optional[dict] = None


class UpdatePatientRequest(BaseModel):
    name: Optional[str] = None
    dob: Optional[str] = None
    insurance_provider: Optional[str] = None
    insurance_member_id: Optional[str] = None
    preferences: Optional[dict] = None


@router.get("")
def list_patients(limit: int = 50, offset: int = 0, db: Client = Depends(get_supabase)):
    return {"patients": patient_db.list_patients(db, limit, offset)}


@router.get("/{patient_id}")
def get_patient(patient_id: str, db: Client = Depends(get_supabase)):
    patient = patient_db.get_patient_by_id(db, patient_id)
    if not patient:
        raise HTTPException(status_code=404, detail="Patient not found")
    interactions = get_patient_interactions(db, patient_id)
    return {"patient": patient, "recent_interactions": interactions}


@router.post("")
def create_patient(body: CreatePatientRequest, db: Client = Depends(get_supabase)):
    existing = patient_db.get_patient_by_phone(db, body.phone_number)
    if existing:
        raise HTTPException(status_code=409, detail="Patient with this phone number already exists")
    patient = patient_db.create_patient(db, body.model_dump(exclude_none=True))
    return {"patient": patient}


@router.patch("/{patient_id}")
def update_patient(patient_id: str, body: UpdatePatientRequest, db: Client = Depends(get_supabase)):
    patient = patient_db.get_patient_by_id(db, patient_id)
    if not patient:
        raise HTTPException(status_code=404, detail="Patient not found")
    updated = patient_db.update_patient(db, patient_id, body.model_dump(exclude_none=True))
    return {"patient": updated}
