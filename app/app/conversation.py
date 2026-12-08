"""Public conversation API (backwards-compatible with the original project)."""
from datetime import date
from .database import DEFAULT_DB
from .dialogue.dialogue_manager import DialogueManager

_managers = {}

def reply(session_id, message, path=DEFAULT_DB, today=None):
    """Process one message for a session and return the assistant's text reply.

    Existing call signature is retained so app.cli, app.main and tests continue
    to work without changes.
    """
    key = str(path)
    manager = _managers.get(key)
    if manager is None:
        try:
            manager = DialogueManager(path)
        except Exception as error:
            import sqlite3
            if isinstance(error, sqlite3.Error):
                return "Could not complete the request: the database is unavailable. No change was made."
            raise
        _managers[key] = manager
    return manager.reply(session_id, message, today or date.today())
