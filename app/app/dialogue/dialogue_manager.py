"""Dialogue orchestration; business rules remain in app.library."""
import sqlite3
from datetime import date

from ..database import DEFAULT_DB
from ..library import (
    LibraryError, cancel_reservation, lend, list_inventory, overdue, reserve, return_copy,
)
from ..nlp.intent_classifier import classify_intent
from ..dialogue.session_manager import SessionManager
from ..dialogue.slot_filler import fill_slots, next_missing, question_for
from ..responses import response_generator as responses

class DialogueManager:
    def __init__(self, path=DEFAULT_DB):
        self.path = path
        self.sessions = SessionManager(path)

    def reply(self, session_id, message, today=None):
        try:
            return self._reply(session_id, message, today or date.today())
        except sqlite3.Error:
            return "Could not complete the request: the database is unavailable. No change was made."

    def _reply(self, session_id, message, today):
        if not isinstance(message, str) or not message.strip():
            return "Please enter a request. For example: 'How many projectors are available?'"

        state = self.sessions.load(session_id)
        detected = classify_intent(message)

        if detected == "reset":
            self.sessions.clear(session_id)
            return "Request cleared. What would you like to do?"
        if detected == "greeting":
            return responses.greeting()
        if detected == "thanks":
            return "You're welcome! Let me know if you need anything else."
        if detected == "help":
            return responses.help_message()
        if detected == "resume":
            suspended = state.get("suspended", [])
            if not suspended:
                return "There is no paused request to resume."
            previous = suspended.pop()
            state = {"intent": previous["intent"], "slots": previous["slots"],
                     "suspended": suspended}
            self.sessions.save(session_id, state)
            missing = next_missing(state["intent"], state["slots"])
            return (question_for(missing) if missing else
                    "Your previous request is restored. Please continue.")

        # Preserve a pending action when a different actionable intent arrives.
        if detected and detected not in {"greeting", "thanks", "help"}:
            if state.get("intent") and state.get("intent") != detected:
                state.setdefault("suspended", []).append({
                    "intent": state["intent"], "slots": state.get("slots", {}).copy()
                })
            state = {"intent": detected, "slots": {},
                     "suspended": state.get("suspended", [])}

        if not state.get("intent"):
            return responses.unknown()

        intent = state["intent"]
        slots = state.setdefault("slots", {})

        # Inventory can be answered immediately and does not need persistent slots.
        if intent == "inventory":
            try:
                items = list_inventory(self.path, today.isoformat(), today.isoformat())
                # A follow-up such as "projectors" can select an equipment type.
                from ..nlp.entity_extractor import extract_entities
                entities = extract_entities(message, items.keys(), today)
                name = entities.get("equipment_name") or slots.get("equipment_name")
                answer = responses.inventory(items, today.isoformat(), today.isoformat(), name)
            except LibraryError as error:
                answer = responses.failure(error)
            self.sessions.clear(session_id)
            return answer

        if intent == "overdue":
            answer = responses.overdue(overdue(self.path, today))
            self.sessions.clear(session_id)
            return answer

        if intent not in {"reserve", "lend", "return", "cancel_reservation"}:
            self.sessions.clear(session_id)
            return responses.unknown()

        # Pull equipment names from current inventory for entity matching.
        equipment_names = None
        if intent == "inventory":
            equipment_names = list_inventory(self.path).keys()
        fill_slots(message, slots, equipment_names, today)

        missing = next_missing(intent, slots)
        if missing:
            self.sessions.save(session_id, state)
            return question_for(missing)

        try:
            if intent == "reserve":
                result = reserve(slots["copy_id"], slots["member_id"], slots["start"],
                                 slots["end"], self.path, today)
            elif intent == "lend":
                result = lend(slots["copy_id"], slots["member_id"],
                              slots.get("days", 7), self.path, today)
            elif intent == "return":
                result = return_copy(slots["copy_id"], slots["condition"], self.path, today)
            else:
                result = cancel_reservation(slots["reservation_id"], self.path)
            answer = responses.success(intent, result, slots)
        except LibraryError as error:
            # Keep the valid slots so the user can correct an invalid field.
            self.sessions.save(session_id, state)
            return responses.failure(error)

        # Completed request: clear active state. Suspended requests are retained
        # for explicit resumption in a future enhancement, not silently executed.
        suspended = state.get("suspended", [])
        if suspended:
            previous = suspended.pop()
            restored = {"intent": previous["intent"], "slots": previous["slots"],
                        "suspended": suspended}
            self.sessions.save(session_id, restored)
        else:
            self.sessions.clear(session_id)
        return answer
