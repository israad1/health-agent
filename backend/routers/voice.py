import json
import asyncio
from datetime import datetime, timezone
from fastapi import APIRouter, Request, Form, Depends, Response
from fastapi.responses import Response as FastAPIResponse
from typing import Optional
from supabase import Client

from backend.db.database import get_supabase
from backend.db import patients as patient_db
from backend.db.interactions import create_interaction, update_interaction
from backend.agent.memory import load_patient_context
from backend.agent.prompts import build_system_prompt
from backend.agent.conversation import process_turn
from backend.integrations.twilio_handler import (
    build_greeting_twiml,
    build_response_twiml,
    is_end_of_call,
    validate_twilio_request,
)
from backend.config import get_settings

router = APIRouter(prefix="/voice", tags=["voice"])

# In-memory call sessions (use Redis in production)
_call_sessions: dict[str, dict] = {}
# SSE subscribers for live dashboard feed
_sse_queues: list[asyncio.Queue] = []


def _broadcast(event_data: dict):
    for q in _sse_queues:
        try:
            q.put_nowait(event_data)
        except asyncio.QueueFull:
            pass


@router.post("/incoming")
async def handle_incoming_call(
    request: Request,
    From: str = Form(default=""),
    CallSid: str = Form(default=""),
    db: Client = Depends(get_supabase),
):
    settings = get_settings()

    context = await load_patient_context(db, From, settings.ehr_service_url)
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

    interaction_data = {
        "patient_id": patient.id if patient else None,
        "call_sid": CallSid,
        "transcript": [],
        "started_at": datetime.now(timezone.utc).isoformat(),
    }
    interaction = create_interaction(db, interaction_data)

    _call_sessions[CallSid] = {
        "system_prompt": system_prompt,
        "history": [],
        "patient_id": patient.id if patient else None,
        "interaction_id": interaction.id,
        "appointment_booked": False,
    }

    _broadcast({"type": "call_start", "call_sid": CallSid, "patient": patient.name if patient else "New Patient"})

    gather_url = f"{settings.backend_url}/voice/respond"
    twiml = build_greeting_twiml(greeting, gather_url)
    return FastAPIResponse(content=twiml, media_type="application/xml")


@router.post("/respond")
async def handle_speech(
    request: Request,
    CallSid: str = Form(default=""),
    SpeechResult: str = Form(default=""),
    db: Client = Depends(get_supabase),
):
    settings = get_settings()
    session = _call_sessions.get(CallSid)

    if not session:
        twiml = build_response_twiml(
            "I'm sorry, I lost track of our conversation. Please call back.",
            f"{settings.backend_url}/voice/respond",
            end_call=True,
        )
        return FastAPIResponse(content=twiml, media_type="application/xml")

    patient_speech = SpeechResult.strip()
    session["history"].append({"role": "user", "content": patient_speech})

    _broadcast({"type": "transcript", "call_sid": CallSid, "role": "patient", "text": patient_speech})

    agent_text, booked, intent = await process_turn(
        session["system_prompt"],
        session["history"],
        session["patient_id"],
        settings.ehr_service_url,
    )

    session["history"].append({"role": "assistant", "content": agent_text})
    if booked:
        session["appointment_booked"] = True

    _broadcast({"type": "transcript", "call_sid": CallSid, "role": "agent", "text": agent_text})

    update_interaction(db, session["interaction_id"], {
        "transcript": session["history"],
        "intent": intent,
        "appointment_booked": session["appointment_booked"],
    })

    end_call = is_end_of_call(agent_text)
    gather_url = f"{settings.backend_url}/voice/respond"
    twiml = build_response_twiml(agent_text, gather_url, end_call=end_call)
    return FastAPIResponse(content=twiml, media_type="application/xml")


@router.post("/status")
async def handle_status(
    CallSid: str = Form(default=""),
    CallStatus: str = Form(default=""),
    CallDuration: str = Form(default="0"),
    db: Client = Depends(get_supabase),
):
    session = _call_sessions.pop(CallSid, None)
    if session:
        update_interaction(db, session["interaction_id"], {
            "ended_at": datetime.now(timezone.utc).isoformat(),
            "duration_seconds": int(CallDuration or 0),
            "transcript": session["history"],
            "appointment_booked": session["appointment_booked"],
        })
        if session["patient_id"]:
            patient_db.increment_interaction_count(db, session["patient_id"])

    _broadcast({"type": "call_end", "call_sid": CallSid, "status": CallStatus, "duration": CallDuration})
    return {"ok": True}


@router.get("/stream")
async def sse_stream(request: Request):
    """Server-Sent Events endpoint for live dashboard."""
    queue: asyncio.Queue = asyncio.Queue(maxsize=100)
    _sse_queues.append(queue)

    async def event_generator():
        try:
            while True:
                if await request.is_disconnected():
                    break
                try:
                    data = await asyncio.wait_for(queue.get(), timeout=30)
                    yield f"data: {json.dumps(data)}\n\n"
                except asyncio.TimeoutError:
                    yield ": heartbeat\n\n"
        finally:
            _sse_queues.remove(queue)

    from fastapi.responses import StreamingResponse
    return StreamingResponse(event_generator(), media_type="text/event-stream")
