from twilio.twiml.voice_response import VoiceResponse, Gather
from twilio.request_validator import RequestValidator
from fastapi import Request, HTTPException
from backend.config import get_settings


def validate_twilio_request(request: Request, body: bytes) -> bool:
    settings = get_settings()
    if settings.debug:
        return True
    validator = RequestValidator(settings.twilio_auth_token)
    url = str(request.url)
    signature = request.headers.get("X-Twilio-Signature", "")
    return validator.validate(url, body.decode(), signature)


def build_greeting_twiml(greeting_text: str, gather_action_url: str) -> str:
    response = VoiceResponse()
    gather = Gather(
        input="speech",
        action=gather_action_url,
        method="POST",
        speech_timeout="auto",
        language="en-US",
    )
    gather.say(greeting_text, voice="Polly.Joanna")
    response.append(gather)
    response.say("I didn't catch that. Please call back and try again.", voice="Polly.Joanna")
    return str(response)


def build_response_twiml(agent_text: str, gather_action_url: str, end_call: bool = False) -> str:
    response = VoiceResponse()
    if end_call:
        response.say(agent_text, voice="Polly.Joanna")
        response.hangup()
    else:
        gather = Gather(
            input="speech",
            action=gather_action_url,
            method="POST",
            speech_timeout="auto",
            language="en-US",
        )
        gather.say(agent_text, voice="Polly.Joanna")
        response.append(gather)
        response.say("I didn't hear anything. Goodbye, and take care!", voice="Polly.Joanna")
        response.hangup()
    return str(response)


def is_end_of_call(agent_text: str) -> bool:
    end_phrases = ["goodbye", "take care", "have a great", "bye", "farewell", "all set"]
    lower = agent_text.lower()
    return any(phrase in lower for phrase in end_phrases)
