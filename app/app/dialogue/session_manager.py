"""SQLite-backed persistence for one pending conversation per session."""
import json
from ..database import connect, initialize

class SessionManager:
    def __init__(self, path):
        self.path = path
        initialize(path)

    def load(self, session_id):
        with connect(self.path) as db:
            row = db.execute(
                "SELECT state_json FROM conversation_sessions WHERE session_id = ?",
                (session_id,),
            ).fetchone()
        if not row:
            return {}
        try:
            state = json.loads(row["state_json"])
            return state if isinstance(state, dict) else {}
        except (TypeError, json.JSONDecodeError):
            return {}

    def save(self, session_id, state):
        with connect(self.path) as db:
            db.execute("""
                INSERT INTO conversation_sessions (session_id, state_json)
                VALUES (?, ?) ON CONFLICT(session_id)
                DO UPDATE SET state_json = excluded.state_json
            """, (session_id, json.dumps(state)))

    def clear(self, session_id):
        self.save(session_id, {})
