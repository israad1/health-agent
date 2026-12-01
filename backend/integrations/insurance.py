"""
Insurance verification integration.
In production this would call Availity, Change Healthcare, or a payer API.
For demo purposes this returns realistic mock responses.
"""

KNOWN_PAYERS = {
    "aetna": {"name": "Aetna", "copay": 30, "deductible": 1500},
    "bcbs": {"name": "Blue Cross Blue Shield", "copay": 25, "deductible": 2000},
    "cigna": {"name": "Cigna", "copay": 35, "deductible": 1000},
    "unitedhealth": {"name": "UnitedHealthcare", "copay": 40, "deductible": 2500},
    "humana": {"name": "Humana", "copay": 20, "deductible": 1200},
    "medicare": {"name": "Medicare", "copay": 0, "deductible": 240},
    "medicaid": {"name": "Medicaid", "copay": 0, "deductible": 0},
}


def verify_coverage(insurance_provider: str, member_id: str, patient_dob: str) -> dict:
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
