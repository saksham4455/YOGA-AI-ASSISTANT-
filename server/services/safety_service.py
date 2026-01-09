DANGEROUS_KEYWORDS = [
    'heart attack', 'stroke', 'bleeding', 'broken bone', 'fracture', 'unconscious',
    'suicide', 'kill myself', 'medical emergency', 'chest pain', 'severe pain'
]

DISCLAIMER = "I am an AI, not a doctor. If you are experiencing a medical emergency, please call emergency services immediately."

def check_safety(query: str):
    lower_query = query.lower()
    
    for word in DANGEROUS_KEYWORDS:
        if word in lower_query:
            return {
                "isSafe": False,
                "reason": 'Medical Emergency Detected',
                "message": DISCLAIMER
            }
            
    return {"isSafe": True}
