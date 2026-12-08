"""Small, explicit dialogue manager for the supported library requests."""

import json
import re
import sqlite3
from datetime import date

from .database import DEFAULT_DB, connect, initialize
from .library import (
    LibraryError, cancel_reservation, lend, list_inventory, overdue, reserve,
    return_copy,
)


COPY_PATTERN = re.compile(r"\b([PCRDS]\d{2}-\d+)\b", re.I)
MEMBER_PATTERN = re.compile(r"\b(M\d{3})\b", re.I)
DATE_PATTERN = re.compile(r"\b\d{4}-\d{2}-\d{2}\b")
DAYS_PATTERN = re.compile(r"\b(\d+)\s+days?\b", re.I)


def _intent(message):
    text = message.lower().strip()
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
    copy = COPY_PATTERN.search(message)
    member = MEMBER_PATTERN.search(message)
    dates = DATE_PATTERN.findall(message)
    days = DAYS_PATTERN.search(message)
    if copy:
        slots["copy_id"] = copy.group(1).upper()
    if member:
        slots["member_id"] = member.group(1).upper()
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


def _save(session_id, state, path):
    with connect(path) as db:
        db.execute("""
            INSERT INTO conversation_sessions (session_id, state_json)
            VALUES (?, ?) ON CONFLICT(session_id) DO UPDATE SET state_json = excluded.state_json
        """, (session_id, json.dumps(state)))


def _equipment_name(message, inventory):
    text = message.lower()
    for name in inventory:
        if name.lower() in text or name.lower().rstrip("s") + "s" in text:
            return name
    return None


def reply(session_id, message, path=DEFAULT_DB, today=None):
    try:
        return _reply(session_id, message, path, today)
    except sqlite3.Error:
        return "Could not complete the request: the database is unavailable. No change was made."


def _reply(session_id, message, path, today):
    """Return a reply and keep unfinished requests in the session table."""
    if not isinstance(message, str) or not message.strip():
        return "Please enter a request. For example: 'How many projectors are available?'"
    today = today or date.today()
    initialize(path)
    with connect(path) as db:
        row = db.execute(
            "SELECT state_json FROM conversation_sessions WHERE session_id = ?",
            (session_id,),
        ).fetchone()
    state = json.loads(row["state_json"]) if row else {}
    intent = _intent(message)
    if intent == "reset":
        _save(session_id, {}, path)
        return "Request cleared. What would you like to do?"
    if intent and intent != state.get("intent"):
        state = {"intent": intent, "slots": {}}
    elif not intent and not state:
        return ("I can check inventory, reserve a copy, lend a copy, record a return, "
                "or list overdue loans. Please tell me which action you need.")
    intent = state["intent"]
    slots = _extract(message, state.setdefault("slots", {}))

    try:
        if intent == "inventory":
            start = slots.get("start", today.isoformat())
            end = slots.get("end", start)
            items = list_inventory(path, start, end)
            name = _equipment_name(message, items) or slots.get("equipment_name")
            if name:
                slots["equipment_name"] = name
                item = items[name]
                answer = (f"{name}: {item['available']} available out of "
                          f"{item['total']} total for {start} to {end}.")
            else:
                answer = "; ".join(
                    f"{name}: {counts['available']}/{counts['total']} available"
                    for name, counts in items.items()
                ) or "No equipment has been added yet."
        elif intent == "overdue":
            loans = overdue(path, today)
            answer = ("No overdue loans." if not loans else "; ".join(
                f"{row['copy_id']} lent to {row['member_id']}, due {row['due_date']}"
                for row in loans
            ))
        elif intent == "reserve":
            missing = [("copy_id", "Which copy ID do you want to reserve?"),
                       ("member_id", "What is the member ID?"),
                       ("start", "What start date? Use YYYY-MM-DD."),
                       ("end", "What end date? Use YYYY-MM-DD.")]
            for key, question in missing:
                if key not in slots:
                    _save(session_id, state, path)
                    return question
            reservation_id = reserve(
                slots["copy_id"], slots["member_id"], slots["start"],
                slots["end"], path, today,
            )
            answer = (f"Reservation {reservation_id} confirmed: {slots['copy_id']} "
                      f"for {slots['member_id']} from {slots['start']} to {slots['end']}.")
        elif intent == "lend":
            if "copy_id" not in slots:
                _save(session_id, state, path)
                return "Which copy ID should I lend?"
            if "member_id" not in slots:
                _save(session_id, state, path)
                return "What is the member ID?"
            loan = lend(slots["copy_id"], slots["member_id"], slots.get("days", 7), path, today)
            answer = (f"Loan {loan['loan_id']} recorded: {slots['copy_id']} lent to "
                      f"{slots['member_id']}. Due {loan['due_date']}.")
        elif intent == "return":
            if "copy_id" not in slots:
                _save(session_id, state, path)
                return "Which copy ID is being returned?"
            if "condition" not in slots:
                _save(session_id, state, path)
                return "What is its condition: Good, Damaged, or Under repair?"
            result = return_copy(slots["copy_id"], slots["condition"], path, today)
            answer = (f"Return recorded for {slots['copy_id']}. "
                      f"Condition: {result['condition']}.")
        elif intent == "cancel_reservation":
            if "reservation_id" not in slots and message.strip().isdigit():
                slots["reservation_id"] = int(message.strip())
            if "reservation_id" not in slots:
                _save(session_id, state, path)
                return "Which reservation ID should I cancel?"
            cancel_reservation(slots["reservation_id"], path)
            answer = f"Reservation {slots['reservation_id']} cancelled."
        else:
            answer = "I could not identify that action. Please rephrase your request."
    except LibraryError as error:
        answer = f"Could not complete the request: {error}"
    _save(session_id, {}, path)
    return answer
