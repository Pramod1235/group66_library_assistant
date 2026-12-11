"""Date validation and reservation lifecycle regression checks."""

import tempfile
import unittest
from pathlib import Path

from app.database import connect, seed_demo
from app.library import LibraryError, cancel_reservation, list_inventory, reserve


TODAY = "2026-01-10"


class ReservationTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.db = Path(self.temp.name) / "reservations.db"
        seed_demo(self.db)

    def test_invalid_dates_do_not_create_reservations(self):
        for start, end, reason in (
            ("2026-01-09", "2026-01-12", "cannot be in the past"),
            ("2026-01-20", "2026-01-19", "on or after start date"),
            ("2026-02-30", "2026-03-01", "valid date"),
        ):
            with self.subTest(start=start, end=end):
                with self.assertRaisesRegex(LibraryError, reason):
                    reserve("P01-1", "M001", start, end, self.db, TODAY)
        with connect(self.db) as db:
            self.assertEqual(db.execute("SELECT COUNT(*) FROM reservations").fetchone()[0], 0)

    def test_same_day_reservation_and_cancellation_preserve_history(self):
        reservation_id = reserve("P01-1", "M001", TODAY, TODAY, self.db, TODAY)
        self.assertEqual(list_inventory(self.db, TODAY)["Projector"]["available"], 1)
        cancel_reservation(reservation_id, self.db)
        self.assertEqual(list_inventory(self.db, TODAY)["Projector"]["available"], 2)
        with connect(self.db) as db:
            row = db.execute(
                "SELECT status FROM reservations WHERE reservation_id = ?", (reservation_id,)
            ).fetchone()
            self.assertEqual(row["status"], "cancelled")
        with self.assertRaises(LibraryError):
            cancel_reservation(reservation_id, self.db)


if __name__ == "__main__":
    unittest.main()
