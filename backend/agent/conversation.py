import json
from functools import lru_cache
from anthropic import Anthropic
from backend.config import get_settings
from backend.integrations.ehr_client import (
    get_available_slots,
    book_appointment,
    verify_insurance,
)
from backend.db.database import get_supabase
from backend.db.patients import update_patient


@lru_cache()
def get_client() -> Anthropic:
    # Explicit api_key (rather than a bare Anthropic()) so the client picks up
    # ANTHROPIC_API_KEY from our own settings/.env loading, not just the raw
    # process environment.
    return Anthropic(api_key=get_settings().anthropic_api_key)

TOOLS = [
    {
        "name": "get_available_slots",
        "description": "Find available appointment slots for a given specialty and optional date range.",
        "input_schema": {
            "type": "object",
            "properties": {
                "specialty": {
                    "type": "string",
                    "description": "Medical specialty (cardiology, orthopedics, neurology, dermatology, oncology)",
                },
                "date_from": {"type": "string", "description": "Start date YYYY-MM-DD (optional)"},
                "date_to": {"type": "string", "description": "End date YYYY-MM-DD (optional)"},
            },
            "required": ["specialty"],
        },
    },
    {
        "name": "schedule_appointment",
        "description": "Book an appointment for the patient. Only call after patient has confirmed.",
        "input_schema": {
            "type": "object",
            "properties": {
                "patient_id": {"type": "string"},
                "provider_id": {"type": "string"},
                "slot_id": {"type": "string"},
                "specialty": {"type": "string"},
                "chief_complaint": {"type": "string"},
            },
            "required": ["patient_id", "provider_id", "slot_id", "specialty"],
        },
    },
    {
        "name": "check_insurance",
        "description": "Verify a patient's insurance eligibility.",
        "input_schema": {
            "type": "object",
            "properties": {
                "insurance_provider": {"type": "string"},
                "member_id": {"type": "string"},
                "patient_dob": {"type": "string"},
            },
            "required": ["insurance_provider", "member_id"],
        },
    },
    {
        "name": "update_patient_preferences",
        "description": "Save patient communication or scheduling preferences.",
        "input_schema": {
            "type": "object",
            "properties": {
                "patient_id": {"type": "string"},
                "preferences": {
                    "type": "object",
                    "description": "Key-value pairs like {preferred_time: 'morning', contact_method: 'call'}",
                },
            },
            "required": ["patient_id", "preferences"],
        },
    },
]


async def process_turn(
    system_prompt: str,
    conversation_history: list[dict],
    patient_id: str | None,
    ehr_url: str,
) -> tuple[str, bool, str | None]:
    """
    Process one turn of the conversation.
    Returns: (agent_response_text, appointment_booked, detected_intent)
    """
    settings = get_settings()
    appointment_booked = False
    detected_intent: str | None = None

    response = get_client().messages.create(
        model="claude-sonnet-4-6",
        max_tokens=512,
        system=system_prompt,
        tools=TOOLS,
        messages=conversation_history,
    )

    while response.stop_reason == "tool_use":
        tool_results = []
        for block in response.content:
            if block.type != "tool_use":
                continue

            tool_name = block.name
            tool_input = block.input
            result = await _execute_tool(tool_name, tool_input, patient_id, ehr_url)

            if tool_name == "schedule_appointment" and result.get("success"):
                appointment_booked = True
                detected_intent = "appointment_scheduling"
            elif tool_name == "check_insurance":
                detected_intent = detected_intent or "insurance_verification"

            tool_results.append({
                "type": "tool_result",
                "tool_use_id": block.id,
                "content": json.dumps(result),
            })

        conversation_history = conversation_history + [
            {"role": "assistant", "content": response.content},
            {"role": "user", "content": tool_results},
        ]

        response = get_client().messages.create(
            model="claude-sonnet-4-6",
            max_tokens=512,
            system=system_prompt,
            tools=TOOLS,
            messages=conversation_history,
        )

    text = " ".join(block.text for block in response.content if hasattr(block, "text"))
    return text, appointment_booked, detected_intent


async def _execute_tool(tool_name: str, tool_input: dict, patient_id: str | None, ehr_url: str) -> dict:
    settings = get_settings()

    if tool_name == "get_available_slots":
        return await get_available_slots(
            ehr_url,
            tool_input["specialty"],
            tool_input.get("date_from"),
            tool_input.get("date_to"),
        )

    if tool_name == "schedule_appointment":
        result = await book_appointment(ehr_url, tool_input)
        return result

    if tool_name == "check_insurance":
        return await verify_insurance(ehr_url, tool_input)

    if tool_name == "update_patient_preferences":
        if patient_id:
            db = get_supabase()
            update_patient(db, tool_input["patient_id"], {"preferences": tool_input["preferences"]})
        return {"success": True}

    return {"error": f"Unknown tool: {tool_name}"}
