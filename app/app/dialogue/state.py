"""Persist unfinished conversations by session ID."""

import json

from ..database import connect, initialize


def load(session_id, path):
    initialize(path)
    with connect(path) as db:
        row = db.execute(
            "SELECT state_json FROM conversation_sessions WHERE session_id = ?",
            (session_id,),
        ).fetchone()
    return json.loads(row["state_json"]) if row else {}


def save(session_id, state, path):
    with connect(path) as db:
        db.execute("""
            INSERT INTO conversation_sessions (session_id, state_json)
            VALUES (?, ?) ON CONFLICT(session_id) DO UPDATE SET state_json = excluded.state_json
        """, (session_id, json.dumps(state)))
