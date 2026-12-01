"""
Text-based chat testing endpoint — talks to the exact same conversation
engine as real Twilio calls (agent/conversation.py), without needing a phone
number. Sessions live in the same in-memory store as voice calls, so a text
test session also shows up on the dashboard's Live Calls monitor.
"""
import uuid
from datetime import datetime, timezone
from fastapi import APIRouter, Depends
from pydantic import BaseModel
from typing import Optional
from supabase import Client

from backend.db.database import get_supabase
from backend.db import patients as patient_db
from backend.db.interactions import create_interaction, update_interaction
from backend.agent.memory import load_patient_context
from backend.agent.prompts import build_system_prompt
from backend.agent.conversation import process_turn
from backend.config import get_settings
from backend.routers.voice import _call_sessions, _broadcast

router = APIRouter(prefix="/chat", tags=["chat"])


class StartChatRequest(BaseModel):
    phone_number: Optional[str] = None


class ChatMessageRequest(BaseModel):
    session_id: str
    message: str


class EndChatRequest(BaseModel):
    session_id: str


@router.post("/start")
async def start_chat(body: StartChatRequest, db: Client = Depends(get_supabase)):
    settings = get_settings()
    phone = body.phone_number or f"+1555TEST{uuid.uuid4().hex[:4]}"

    context = await load_patient_context(db, phone, settings.ehr_service_url)
    patient = context["patient"]

    system_prompt = build_system_prompt(
        patient,
        context["recent_interactions"],
        context["appointments"],
    )

    if patient:
        greeting = (
            f"Hi {patient.name.split()[0]}, this is HealthAgent from {settings.clinic_name}. "
            f"Good to hear from you again. How can I help you today?"
        )
    else:
        greeting = (
            f"Thank you for calling {settings.clinic_name}. "
            f"This is HealthAgent, your AI scheduling assistant. How can I help you today?"
        )

    session_id = f"text-{uuid.uuid4().hex[:12]}"

    interaction = create_interaction(db, {
        "patient_id": patient.id if patient else None,
        "call_sid": session_id,
        "transcript": [],
        "started_at": datetime.now(timezone.utc).isoformat(),
    })

    _call_sessions[session_id] = {
        "system_prompt": system_prompt,
        "history": [{"role": "assistant", "content": greeting}],
        "patient_id": patient.id if patient else None,
        "interaction_id": interaction.id,
        "appointment_booked": False,
    }

    _broadcast({
        "type": "call_start",
        "call_sid": session_id,
        "patient": patient.name if patient else "New Patient (text test)",
    })
    _broadcast({"type": "transcript", "call_sid": session_id, "role": "agent", "text": greeting})

    return {
        "session_id": session_id,
        "greeting": greeting,
        "patient_name": patient.name if patient else None,
    }


@router.post("/message")
async def send_message(body: ChatMessageRequest, db: Client = Depends(get_supabase)):
    settings = get_settings()
    session = _call_sessions.get(body.session_id)
    if not session:
        return {"error": "Session not found or expired. Start a new chat."}

    session["history"].append({"role": "user", "content": body.message})
    _broadcast({"type": "transcript", "call_sid": body.session_id, "role": "patient", "text": body.message})

    agent_text, booked, intent = await process_turn(
        session["system_prompt"],
        session["history"],
        session["patient_id"],
        settings.ehr_service_url,
    )

    session["history"].append({"role": "assistant", "content": agent_text})
    if booked:
        session["appointment_booked"] = True

    _broadcast({"type": "transcript", "call_sid": body.session_id, "role": "agent", "text": agent_text})

    update_interaction(db, session["interaction_id"], {
        "transcript": session["history"],
        "intent": intent,
        "appointment_booked": session["appointment_booked"],
    })

    return {"response": agent_text, "booked": booked, "intent": intent}


@router.post("/end")
async def end_chat(body: EndChatRequest, db: Client = Depends(get_supabase)):
    session = _call_sessions.pop(body.session_id, None)
    if session:
        update_interaction(db, session["interaction_id"], {
            "ended_at": datetime.now(timezone.utc).isoformat(),
            "transcript": session["history"],
            "appointment_booked": session["appointment_booked"],
        })
        if session["patient_id"]:
            patient_db.increment_interaction_count(db, session["patient_id"])
        _broadcast({"type": "call_end", "call_sid": body.session_id, "status": "completed", "duration": "0"})
    return {"ok": True}
