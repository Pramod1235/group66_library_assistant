"""Recognize supported requests and collect values from chat text."""

import re
from datetime import date

COPY_PATTERN = re.compile(r"\b([PCRDS]\d{2})-(\d+)\b", re.I)
MEMBER_PATTERN = re.compile(r"\bM(\d{1,3})(?![\w-])", re.I)
DATE_PATTERN = re.compile(r"\b\d{4}-\d{2}-\d{2}\b")
DAYS_PATTERN = re.compile(r"\b(\d+)\s+days?\b", re.I)


def _intent(message):
    """
    Identify the user's conversational intent.

    Recognizes supported requests such as:
    - Inventory inquiry.
    - Equipment reservation.
    - Equipment lending.
    - Equipment return.
    - Reservation cancellation.
    - Overdue inquiry.
    - Equipment information.

    Returns:
        Identified intent or None.
    """
    text = message.lower().strip()
    if re.fullmatch(r"(hi|hello|hey)[!.]?", text):
        return "greeting"
    if re.search(r"\b(what is|what's|tell me about|describe)\s+(?:the\s+)?[pcrds]\d{2}-\d+\b", text):
        return "copy_info"
    if re.search(r"\bcancel reservation\b", text):
        return "cancel_reservation"
    if text in {"reset", "cancel", "start over"}:
        return "reset"
    if re.search(r"\b(return|check in)\b", text):
        return "return"
    if re.search(r"\b(reserve|book)\b", text):
        return "reserve"
    if re.search(r"\b(lend|loan|check out)\b", text):
        return "lend"
    if "overdue" in text:
        return "overdue"
    if re.search(r"\b(available|availability|how many|inventory|list equipment)\b", text):
        return "inventory"
    return None

def _extract(message, slots):
    """
    Extract entities and update conversation slots.

    Supported entities include:
    - Equipment copy ID.
    - Member ID.
    - Reservation dates.
    - Loan duration.
    - Reservation ID.
    - Return condition.

    Returns:
        Updated conversation slot dictionary.
    """
    copy = COPY_PATTERN.search(message)
    member = MEMBER_PATTERN.search(message)
    dates = DATE_PATTERN.findall(message)
    days = DAYS_PATTERN.search(message)
    if copy:
        # Accept P01-01 as another way of writing the stored ID P01-1.
        slots["copy_id"] = f"{copy.group(1).upper()}-{int(copy.group(2))}"
    if member:
        slots["member_id"] = f"M{int(member.group(1)):03d}"
    if len(dates) >= 2:
        slots["start"] = dates[0]
        slots["end"] = dates[1]
    elif len(dates) == 1:
        if "start" in slots:
            slots["end"] = dates[0]
        else:
            slots["start"] = dates[0]
    if days:
        slots["days"] = int(days.group(1))
    reservation = re.search(r"\b(?:reservation\s+)?#?(\d+)\b", message, re.I)
    if reservation and "reservation" in message.lower():
        slots["reservation_id"] = int(reservation.group(1))
    match = re.search(r"\b(good|damaged|under repair)\b", message, re.I)
    if match:
        slots["condition"] = match.group(1).capitalize()
    return slots

def _equipment_name(message, inventory):
    text = message.lower()
    for name in inventory:
        if name.lower() in text or name.lower().rstrip("s") + "s" in text:
            return name
    return None

def _valid_date(value):
    try:
        date.fromisoformat(value)
        return True
    except ValueError:
        return False
