"""Transparent rule-based intent classification for Group 66.

The classifier is deliberately deterministic and easy to explain in a Phase I viva.
It returns one of the supported intents or None when the message is unclear.
"""
import re

INTENT_PATTERNS = {
    "cancel_reservation": [
        r"\b(cancel|delete|remove)\b.*\b(reservation|booking)\b",
        r"\b(cancel|delete|remove)\s+(?:my\s+)?booking\b",
    ],
    "reset": [r"^\s*(reset|cancel|start over|clear request|forget this request)\s*[.!]?\s*$"],
    "return": [
        r"\b(return|give back|hand back|bring back|check in)\b",
        r"\b(?:i have|i've)\s+returned\b",
    ],
    "reserve": [
        r"\b(reserve|reservation|book|booking)\b",
        r"\b(save|hold)\b.*\b(for me|for)\b",
    ],
    "lend": [
        r"\b(lend|loan|borrow|check out|checkout|issue)\b",
        r"\bcan i (?:take|borrow)\b",
    ],
    "overdue": [
        r"\b(overdue|past due|late returns?|not returned on time)\b",
        r"\bwhich .* due date has passed\b",
    ],
    "inventory": [
        r"\b(available|availability|free|in stock|inventory|how many|list|show)\b",
        r"\bwhat equipment\b",
        r"\bwhich (?:items|equipment|devices)\b",
        r"\bdo you have\b",
        r"\bis there .* (?:available|free)\b",
    ],
    "help": [r"^\s*(help|what can you do|options|commands)\s*[?.!]*\s*$"],
    "greeting": [r"^\s*(hi|hello|hey|good morning|good afternoon|good evening)\s*[!.]*\s*$"],
    "thanks": [r"^\s*(thanks|thank you|thx)\s*[!.]*\s*$"],
    "resume": [r"^\s*(resume|continue previous|go back to previous request)\s*[.!]?\s*$"],
}

def classify_intent(message):
    """Return an intent label or None; cancellation/reset take precedence."""
    if not isinstance(message, str) or not message.strip():
        return None
    text = re.sub(r"\s+", " ", message.lower()).strip()
    for intent in ("reset", "cancel_reservation", "return", "reserve", "lend",
                   "overdue", "inventory", "help", "greeting", "thanks", "resume"):
        for pattern in INTENT_PATTERNS[intent]:
            if re.search(pattern, text, re.I):
                return intent
    return None

# Backwards-compatible name used by older code/tests.
_intent = classify_intent
