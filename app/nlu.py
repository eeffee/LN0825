# app/nlu.py
# -----------------------------
# Minimal NLU helpers: detect language and intent via keywords,
# and a tiny FAQ dictionary for hours/address/phone.

import langid

# Map intents to keyword lists (quick & dirty PoC)
INTENTS = {
    "reservation": ["reserve", "book", "booking", "table", "rezervasyon"],
    "faq": ["open", "hour", "address", "menu", "halal", "vegan", "gluten", "location", "nerede"],
}

# FAQ answer templates (we format with config values at runtime)
FAQ = {
    "hours": "We are open {hours}.",
    "address": "Our address is {address}.",
    "phone": "You can also reach us at {phone}.",
}

def detect_lang(text: str) -> str:
    """Return ISO language code (e.g., 'en', 'tr')."""
    lang, _ = langid.classify(text)
    return lang

def detect_intent(text: str) -> str:
    """Very naive keyword-based intent detection."""
    t = (text or "").lower()
    for intent, kws in INTENTS.items():
        if any(k in t for k in kws):
            return intent
    return "unknown"

# TO TEST:
#python - <<'PY'
#from app.nlu import detect_lang, detect_intent
#print(detect_lang("Hello, I want to book a table"))  # en
#print(detect_lang("Merhaba, rezervasyon yapmak istiyorum"))  # tr
#print(detect_intent("I want to book a table"))  # reservation
#print(detect_intent("What are your opening hours?"))  # faq
#PY