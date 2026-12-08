"""Reproducible demonstration with fictional records and a fixed clock."""

import tempfile
from datetime import date
from pathlib import Path

from .conversation import reply
from .database import seed_demo


def main():
    with tempfile.TemporaryDirectory() as folder:
        db = Path(folder) / "demo.db"
        seed_demo(db)
        cases = [
            ("inventory", date(2026, 1, 10), "How many projectors are available?"),
            ("reservation", date(2026, 1, 10),
             "Reserve P01-1 for M001 from 2026-01-20 to 2026-01-22"),
            ("conflict", date(2026, 1, 10),
             "Reserve P01-1 for M002 from 2026-01-21 to 2026-01-23"),
            ("lending", date(2026, 1, 10), "Lend C01-1 to M001 for 2 days"),
            ("overdue", date(2026, 1, 13), "Show overdue loans"),
            ("return", date(2026, 1, 13), "Return C01-1 damaged"),
            ("damage check", date(2026, 1, 13), "Lend C01-1 to M002"),
            ("multi-turn", date(2026, 1, 10), "Reserve R01-1"),
            ("multi-turn", date(2026, 1, 10), "M001"),
            ("multi-turn", date(2026, 1, 10), "2026-01-24"),
            ("multi-turn", date(2026, 1, 10), "2026-01-26"),
        ]
        for session, today, message in cases:
            print(f"[{session}; clock={today}] User: {message}")
            print("Assistant:", reply(session, message, db, today))
            print()


if __name__ == "__main__":
    main()
