import sqlite3
from contextlib import contextmanager
from pathlib import Path


DEFAULT_DB = Path(__file__).resolve().parents[1] / "community_lib.db"


@contextmanager
def connect(path=DEFAULT_DB):
    db = sqlite3.connect(path, timeout=10)
    db.row_factory = sqlite3.Row
    db.execute("PRAGMA foreign_keys = ON")
    try:
        yield db
        db.commit()
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()


def initialize(path=DEFAULT_DB):
    with connect(path) as db:
        db.executescript("""
            CREATE TABLE IF NOT EXISTS equipment (
                equipment_id INTEGER PRIMARY KEY,
                name TEXT NOT NULL UNIQUE,
                description TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS copies (
                copy_id TEXT PRIMARY KEY,
                equipment_id INTEGER NOT NULL REFERENCES equipment(equipment_id),
                condition TEXT NOT NULL DEFAULT 'Good'
                    CHECK (condition IN ('Good', 'Damaged', 'Under repair'))
            );

            CREATE TABLE IF NOT EXISTS members (
                member_id TEXT PRIMARY KEY,
                name TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS loans (
                loan_id INTEGER PRIMARY KEY,
                copy_id TEXT NOT NULL REFERENCES copies(copy_id),
                member_id TEXT NOT NULL REFERENCES members(member_id),
                checkout_date TEXT NOT NULL,
                due_date TEXT NOT NULL,
                returned_date TEXT,
                return_condition TEXT
                    CHECK (return_condition IN ('Good', 'Damaged', 'Under repair'))
            );
            CREATE UNIQUE INDEX IF NOT EXISTS one_open_loan_per_copy
                ON loans(copy_id) WHERE returned_date IS NULL;

            CREATE TABLE IF NOT EXISTS reservations (
                reservation_id INTEGER PRIMARY KEY,
                copy_id TEXT NOT NULL REFERENCES copies(copy_id),
                member_id TEXT NOT NULL REFERENCES members(member_id),
                start_date TEXT NOT NULL,
                end_date TEXT NOT NULL,
                status TEXT NOT NULL DEFAULT 'active'
                    CHECK (status IN ('active', 'cancelled', 'fulfilled')),
                CHECK (start_date <= end_date)
            );

            CREATE TABLE IF NOT EXISTS conversation_sessions (
                session_id TEXT PRIMARY KEY,
                state_json TEXT NOT NULL
            );
        """)


def seed_demo(path=DEFAULT_DB):
    """Add fictional records. Safe to run more than once."""
    initialize(path)
    equipment = [
        (1, "Projector", "Portable projector"),
        (2, "Camera", "Digital camera"),
        (3, "Cleaning robot", "Floor cleaning robot"),
        (4, "Drone", "Small camera drone"),
        (5, "Speakers", "Portable speaker set"),
    ]
    with connect(path) as db:
        db.executemany(
            "INSERT OR IGNORE INTO equipment VALUES (?, ?, ?)", equipment
        )
        for equipment_id, name, _ in equipment:
            prefix = {1: "P", 2: "C", 3: "R", 4: "D", 5: "S"}[equipment_id]
            db.executemany(
                "INSERT OR IGNORE INTO copies VALUES (?, ?, 'Good')",
                [(f"{prefix}01-{n}", equipment_id) for n in (1, 2)],
            )
        db.executemany(
            "INSERT OR IGNORE INTO members VALUES (?, ?)",
            [("M001", "Sample Member One"), ("M002", "Sample Member Two")],
        )
