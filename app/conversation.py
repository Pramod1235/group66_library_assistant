"""Coordinate library requests while parsing, state, and wording live in small modules."""

import sqlite3
from datetime import date

from .database import DEFAULT_DB
from .dialogue.catalog import _name_for_copy, _copy_question, _copy_details, _member_question
from .dialogue.state import load, save
from .library import (
    LibraryError, cancel_reservation, lend, list_inventory, overdue, reserve,
    return_copy,
)
from .nlp.parser import _intent, _extract, _equipment_name, _valid_date
from .responses import messages


def _save(session_id, state, path):
    save(session_id, state, path)


def _recover(session_id, state, error, path):
    """Keep valid details and ask only for the field that needs correction."""
    slots = state["slots"]
    reason = str(error)
    if reason == "End date must be on or after start date.":
        slots.pop("end", None)
        next_step = f"Please enter an end date on or after {slots['start']}."
    elif reason == "Use a valid date in YYYY-MM-DD format.":
        invalid = next((key for key in ("start", "end") if key in slots
                        and not _valid_date(slots[key])), None)
        if invalid == "start":
            slots.pop("start", None)
            slots.pop("end", None)
            next_step = "Please enter a valid start date in YYYY-MM-DD format."
        else:
            slots.pop("end", None)
            next_step = "Please enter a valid end date in YYYY-MM-DD format."
    elif reason == "Reservation start date cannot be in the past.":
        slots.pop("start", None)
        slots.pop("end", None)
        next_step = "Please enter a new start date."
    elif reason.startswith("Copy ") and reason.endswith(" does not exist."):
        bad_copy = slots.get("copy_id", "")
        slots["equipment_name"] = slots.get("equipment_name") or _name_for_copy(path, bad_copy)
        slots.pop("copy_id", None)
        next_step = _copy_question(path, slots.get("equipment_name"))
    elif reason.startswith("Member ") and reason.endswith(" does not exist."):
        slots.pop("member_id", None)
        next_step = _member_question(path)
    elif ("already on loan" in reason or "conflicting reservation" in reason
          or "already has a reservation" in reason or "cannot be lent" in reason
          or "cannot be reserved" in reason or "No active loan exists" in reason):
        bad_copy = slots.get("copy_id", "")
        slots["equipment_name"] = slots.get("equipment_name") or _name_for_copy(path, bad_copy)
        slots.pop("copy_id", None)
        next_step = _copy_question(path, slots.get("equipment_name"), bad_copy)
    elif "Loan length" in reason:
        slots.pop("days", None)
        next_step = "Please choose a loan length between 1 and 30 days."
    else:
        next_step = "Please correct the request, or type 'reset' to start over."
    _save(session_id, state, path)
    return f"Could not complete the request: {reason} {next_step}"


def reply(session_id, message, path=DEFAULT_DB, today=None):
    """
    Process a user message within a conversation session.

    Maintains session-specific context and delegates
    request processing to the dialogue logic.

    Returns:
        Natural-language assistant response.
    """
    try:
        return _reply(session_id, message, path, today)
    except sqlite3.Error:
        return messages.database_unavailable()


def _reply(session_id, message, path, today):
    """Return a reply and keep unfinished requests in the session table."""
    if not isinstance(message, str) or not message.strip():
        return "Please enter a request. For example: 'How many projectors are available?'"
    today = today or date.today()
    state = load(session_id, path)
    intent = _intent(message)
    if intent == "reset":
        _save(session_id, {}, path)
        return "Request cleared. What would you like to do?"
    if intent == "greeting":
        return messages.greeting()
    if intent == "copy_info":
        answer = _copy_details(path, message, today)
        if state.get("intent") in {"lend", "reserve"}:
            answer += " Your request is still open. Reply with the copy ID you want to use."
        return answer
    if intent and intent != state.get("intent"):
        state = {"intent": intent, "slots": {}}
    elif not intent and not state:
        return messages.help_message()
    intent = state["intent"]
    slots = _extract(message, state.setdefault("slots", {}))
    if intent in {"reserve", "lend"} and "copy_id" not in slots:
        name = _equipment_name(message, list_inventory(path))
        if name:
            slots["equipment_name"] = name

    try:
        if intent == "inventory":
            start = slots.get("start", today.isoformat())
            end = slots.get("end", start)
            items = list_inventory(path, start, end)
            name = _equipment_name(message, items) or slots.get("equipment_name")
            if name:
                slots["equipment_name"] = name
            answer = messages.inventory(name, items, start, end)
        elif intent == "overdue":
            loans = overdue(path, today)
            answer = messages.overdue(loans)
        elif intent == "reserve":
            missing = [("copy_id", _copy_question(path, slots.get("equipment_name"))),
                       ("member_id", _member_question(path)),
                       ("start", "What start date? Use YYYY-MM-DD."),
                       ("end", "What end date? Use YYYY-MM-DD.")]
            for key, question in missing:
                if key not in slots:
                    _save(session_id, state, path)
                    if key == "member_id" and message.strip().upper().startswith("M"):
                        return "I couldn't recognize that member ID. " + question
                    return question
            reservation_id = reserve(
                slots["copy_id"], slots["member_id"], slots["start"],
                slots["end"], path, today,
            )
            answer = messages.reservation(reservation_id, slots)
        elif intent == "lend":
            if "copy_id" not in slots:
                _save(session_id, state, path)
                return _copy_question(path, slots.get("equipment_name"))
            if "member_id" not in slots:
                _save(session_id, state, path)
                return _member_question(path)
            loan = lend(slots["copy_id"], slots["member_id"], slots.get("days", 7), path, today)
            answer = messages.loan(loan, slots)
        elif intent == "return":
            if "copy_id" not in slots:
                _save(session_id, state, path)
                return "Which copy ID is being returned?"
            if "condition" not in slots:
                _save(session_id, state, path)
                return "What is its condition: Good, Damaged, or Under repair?"
            result = return_copy(slots["copy_id"], slots["condition"], path, today)
            answer = messages.returned(result, slots)
        elif intent == "cancel_reservation":
            if "reservation_id" not in slots and message.strip().isdigit():
                slots["reservation_id"] = int(message.strip())
            if "reservation_id" not in slots:
                _save(session_id, state, path)
                return "Which reservation ID should I cancel?"
            cancel_reservation(slots["reservation_id"], path)
            answer = messages.cancelled(slots["reservation_id"])
        else:
            answer = "I could not identify that action. Please rephrase your request."
    except LibraryError as error:
        return _recover(session_id, state, error, path)
    _save(session_id, {}, path)
    return answer
