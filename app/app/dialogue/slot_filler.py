"""Merge extracted entities into dialogue slots and validate required fields."""
from ..nlp.entity_extractor import extract_entities

REQUIRED = {
    "reserve": ("copy_id", "member_id", "start", "end"),
    "lend": ("copy_id", "member_id"),
    "return": ("copy_id", "condition"),
    "cancel_reservation": ("reservation_id",),
}

QUESTIONS = {
    "copy_id": "Which equipment copy ID? For example, P01-1.",
    "member_id": "What is the member ID? For example, M001.",
    "start": "What start date? You can use YYYY-MM-DD, tomorrow, or 20 December.",
    "end": "What end date? You can use YYYY-MM-DD, tomorrow, or 22 December.",
    "condition": "What is its condition: Good, Damaged, or Under repair?",
    "reservation_id": "Which reservation ID should I cancel?",
}

def fill_slots(message, slots, equipment_names=None, today=None):
    """Extract and merge fields. Explicit new values replace previous values."""
    extracted = extract_entities(message, equipment_names, today)
    for key, value in extracted.items():
        if key == "date":
            # A date-only answer fills the first missing reservation date.
            if "start" not in slots:
                slots["start"] = value
            elif "end" not in slots:
                slots["end"] = value
            else:
                slots["start"] = value
        else:
            slots[key] = value
    return slots

def next_missing(intent, slots):
    for key in REQUIRED.get(intent, ()):
        if key not in slots:
            return key
    return None

def question_for(key):
    return QUESTIONS.get(key, "Could you provide the missing information?")
