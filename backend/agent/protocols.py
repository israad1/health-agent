SPECIALTY_KEYWORDS: dict[str, list[str]] = {
    "cardiology": [
        "chest pain", "palpitations", "shortness of breath", "heart", "irregular heartbeat",
        "blood pressure", "cardiac", "arrhythmia", "echocardiogram",
    ],
    "orthopedics": [
        "joint pain", "knee", "hip", "shoulder", "fracture", "bone", "spine",
        "back pain", "mobility", "arthritis", "torn", "ligament",
    ],
    "neurology": [
        "headache", "migraine", "seizure", "memory", "numbness", "tremor",
        "dizzy", "stroke", "ms", "multiple sclerosis", "parkinson",
    ],
    "dermatology": [
        "rash", "skin", "mole", "acne", "eczema", "psoriasis", "itching",
        "lesion", "biopsy", "breakout",
    ],
    "oncology": [
        "cancer", "tumor", "chemotherapy", "radiation", "oncology", "biopsy result",
        "lymph node", "mass", "malignant",
    ],
}


def detect_specialty(text: str) -> str | None:
    text_lower = text.lower()
    for specialty, keywords in SPECIALTY_KEYWORDS.items():
        if any(kw in text_lower for kw in keywords):
            return specialty
    return None
