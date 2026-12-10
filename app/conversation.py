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


def _save(session_id, state, path):
    """
    Persist pending conversation state in SQLite.

    Stores session-specific state as JSON so that
    information can be reused across conversation turns.
    """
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


def _name_for_copy(path, copy_id):
    prefix = copy_id.split("-", 1)[0] + "-%"
    with connect(path) as db:
        row = db.execute("""
            SELECT e.name FROM copies c
            JOIN equipment e ON e.equipment_id = c.equipment_id
            WHERE c.copy_id LIKE ? LIMIT 1
        """, (prefix,)).fetchone()
    return row["name"] if row else None


def _copy_question(path, equipment_name=None, exclude_id=None):
    with connect(path) as db:
        rows = db.execute("""
            SELECT c.copy_id, e.name FROM copies c
            JOIN equipment e ON e.equipment_id = c.equipment_id
            WHERE c.condition = 'Good' AND (? IS NULL OR e.name = ?)
              AND c.copy_id != ?
            ORDER BY c.copy_id
        """, (equipment_name, equipment_name, exclude_id or "")).fetchall()
    choices = ", ".join(f"{row['copy_id']} ({row['name']})" for row in rows)
    if not choices:
        return "No good-condition copies are listed."
    example = rows[0]["copy_id"]
    prefix, number = example.rsplit("-", 1)
    return (f"Which copy ID? {equipment_name or 'Good'} copy IDs: {choices}. "
            f"For example, {example} and {prefix}-{int(number):02d} mean the same copy.")


def _copy_details(path, message, today):
    match = COPY_PATTERN.search(message)
    copy_id = f"{match.group(1).upper()}-{int(match.group(2))}"
    with connect(path) as db:
        row = db.execute("""
            SELECT e.name, e.description, c.condition,
                   EXISTS(SELECT 1 FROM loans l WHERE l.copy_id = c.copy_id
                          AND l.returned_date IS NULL) AS on_loan,
                   EXISTS(SELECT 1 FROM reservations r WHERE r.copy_id = c.copy_id
                          AND r.status = 'active' AND r.start_date <= ?
                          AND r.end_date >= ?) AS reserved_today
            FROM copies c JOIN equipment e ON e.equipment_id = c.equipment_id
            WHERE c.copy_id = ?
        """, (today.isoformat(), today.isoformat(), copy_id)).fetchone()
    if row is None:
        return f"I couldn't find {copy_id}. " + _copy_question(path)
    if row["condition"] != "Good":
        status = "not available for lending"
    elif row["on_loan"]:
        status = "currently on loan"
    elif row["reserved_today"]:
        status = "reserved today"
    else:
        status = "available today"
    return (f"{copy_id} is a {row['name']} ({row['description']}). "
            f"Condition: {row['condition']}. Status: {status}.")


def _member_question(path):
    with connect(path) as db:
        rows = db.execute("SELECT member_id FROM members ORDER BY member_id").fetchall()
    choices = ", ".join(row["member_id"] for row in rows)
    return (f"What is the member ID? Known IDs: {choices}. "
            "For example, M1 and M001 mean the same member.") if choices else "No members are registered yet."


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


def _valid_date(value):
    try:
        date.fromisoformat(value)
        return True
    except ValueError:
        return False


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
        return ("Database unavailable. The action could not be confirmed; "
                "check the record before retrying because it may have committed.")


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
    if intent == "greeting":
        return "Hello! I can help with equipment, lending, returns, and reservations. What would you like to do?"
    if intent == "copy_info":
        answer = _copy_details(path, message, today)
        if state.get("intent") in {"lend", "reserve"}:
            answer += " Your request is still open. Reply with the copy ID you want to use."
        return answer
    if intent and intent != state.get("intent"):
        state = {"intent": intent, "slots": {}}
    elif not intent and not state:
        return ("I can check inventory, reserve a copy, lend a copy, record a return, "
                "or list overdue loans. Please tell me which action you need.")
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
            answer = (f"Reservation {reservation_id} confirmed: {slots['copy_id']} "
                      f"for {slots['member_id']} from {slots['start']} to {slots['end']}.")
        elif intent == "lend":
            if "copy_id" not in slots:
                _save(session_id, state, path)
                return _copy_question(path, slots.get("equipment_name"))
            if "member_id" not in slots:
                _save(session_id, state, path)
                return _member_question(path)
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
        return _recover(session_id, state, error, path)
    _save(session_id, {}, path)
    return answer
