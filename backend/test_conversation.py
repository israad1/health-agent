"""
Quick integration test — runs a full multi-turn patient conversation
without needing a Twilio phone call.
Usage: python -m backend.test_conversation
"""
import asyncio
from backend.agent.conversation import process_turn
from backend.agent.prompts import build_system_prompt
from backend.db.models import Patient, Interaction
from backend.config import get_settings

MOCK_PATIENT = Patient(
    id="test-patient-001",
    phone_number="+15551001001",
    name="Sarah Mitchell",
    dob="1985-03-12",
    insurance_provider="Aetna",
    insurance_member_id="AET123456789",
    preferences={"preferred_time": "morning"},
    interaction_count=4,
)

MOCK_INTERACTIONS = [
    Interaction(
        id="int-001",
        patient_id="test-patient-001",
        call_sid="test-sid",
        transcript=[],
        intent="appointment_scheduling",
        specialty="cardiology",
    )
]

async def run_test():
    settings = get_settings()
    system_prompt = build_system_prompt(MOCK_PATIENT, MOCK_INTERACTIONS, [])

    conversation = []
    turns = [
        "Hi, I've been having some chest pain and palpitations for the past week.",
        "Yes, it gets worse when I walk up stairs.",
        "Morning works best, sometime next week if possible.",
        "Thursday at 9am with Dr. Vasquez sounds great, please book it.",
    ]

    print(f"\n{'='*60}")
    print("HealthAgent — Conversation Test")
    print(f"Patient: {MOCK_PATIENT.name} | Previous calls: {MOCK_PATIENT.interaction_count}")
    print(f"{'='*60}\n")

    for turn in turns:
        conversation.append({"role": "user", "content": turn})
        print(f"Patient: {turn}")

        response, booked, intent = await process_turn(
            system_prompt, conversation, MOCK_PATIENT.id, settings.ehr_service_url
        )

        conversation.append({"role": "assistant", "content": response})
        print(f"Agent:   {response}")
        if booked:
            print("[✓ Appointment booked]")
        if intent:
            print(f"[Intent detected: {intent}]")
        print()


if __name__ == "__main__":
    asyncio.run(run_test())
