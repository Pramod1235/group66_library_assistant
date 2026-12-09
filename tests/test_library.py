import tempfile
import unittest
import sqlite3
from datetime import date
from pathlib import Path
from unittest.mock import patch

from app.conversation import reply
from app.database import connect, seed_demo
from app.library import LibraryError, lend, list_inventory, overdue, reserve, return_copy


TODAY = date(2026, 1, 10)


class LibraryTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.db = Path(self.temp.name) / "test.db"
        seed_demo(self.db)

    def tearDown(self):
        self.temp.cleanup()

    def test_inventory_counts_physical_copies(self):
        counts = list_inventory(self.db, TODAY)
        self.assertEqual(counts["Projector"], {"total": 2, "available": 2})
        self.assertEqual(len(counts), 5)

    def test_lending_blocks_second_loan_then_return_releases_copy(self):
        first = lend("P01-1", "M001", 7, self.db, TODAY)
        self.assertEqual(first["due_date"], "2026-01-17")
        with self.assertRaisesRegex(LibraryError, "already on loan"):
            lend("P01-1", "M002", 7, self.db, TODAY)
        self.assertEqual(list_inventory(self.db, TODAY)["Projector"]["available"], 1)
        return_copy("P01-1", "Good", self.db, TODAY)
        self.assertEqual(list_inventory(self.db, TODAY)["Projector"]["available"], 2)

    def test_damaged_return_cannot_be_lent(self):
        lend("C01-1", "M001", 7, self.db, TODAY)
        return_copy("C01-1", "Damaged", self.db, TODAY)
        with self.assertRaisesRegex(LibraryError, "damaged"):
            lend("C01-1", "M002", 7, self.db, TODAY)
        self.assertEqual(list_inventory(self.db, TODAY)["Camera"]["available"], 1)

    def test_reservation_conflict_and_nonoverlapping_dates(self):
        reserve("R01-1", "M001", "2026-01-20", "2026-01-22", self.db, TODAY)
        with self.assertRaisesRegex(LibraryError, "already has a reservation"):
            reserve("R01-1", "M002", "2026-01-22", "2026-01-23", self.db, TODAY)
        reserve("R01-1", "M002", "2026-01-23", "2026-01-25", self.db, TODAY)
        self.assertEqual(
            list_inventory(self.db, "2026-01-21")["Cleaning robot"]["available"], 1
        )

    def test_reservation_blocks_conflicting_loan(self):
        reserve("D01-1", "M001", "2026-01-12", "2026-01-15", self.db, TODAY)
        with self.assertRaisesRegex(LibraryError, "conflicting reservation"):
            lend("D01-1", "M002", 7, self.db, TODAY)
        with connect(self.db) as db:
            count = db.execute("SELECT COUNT(*) FROM loans").fetchone()[0]
        self.assertEqual(count, 0)

    def test_cancelled_reservation_releases_dates(self):
        reserve("D01-1", "M001", "2026-01-20", "2026-01-22", self.db, TODAY)
        self.assertIn(
            "cancelled", reply("s5", "Cancel reservation 1", self.db, TODAY)
        )
        reserve("D01-1", "M002", "2026-01-20", "2026-01-22", self.db, TODAY)

    def test_overdue_and_not_yet_overdue(self):
        lend("S01-1", "M001", 2, self.db, TODAY)
        self.assertEqual(overdue(self.db, "2026-01-12"), [])
        self.assertEqual(overdue(self.db, "2026-01-13")[0]["copy_id"], "S01-1")

    def test_multiturn_reservation_remembers_details(self):
        self.assertIn("member ID", reply("s1", "Reserve P01-1", self.db, TODAY))
        self.assertIn("start date", reply("s1", "M001", self.db, TODAY))
        self.assertIn("end date", reply("s1", "2026-01-20", self.db, TODAY))
        self.assertIn(
            "Reservation 1 confirmed",
            reply("s1", "2026-01-22", self.db, TODAY),
        )

    def test_reservation_recovers_from_bad_end_date(self):
        first = reply("correction", "Reserve 1 projector", self.db, TODAY)
        self.assertIn("P01-1", first)
        self.assertIn("member ID", reply("correction", "P01-01", self.db, TODAY))
        self.assertIn("Known IDs", reply("correction", "M01-01", self.db, TODAY))
        self.assertIn("start date", reply("correction", "M01", self.db, TODAY))
        self.assertIn("end date", reply("correction", "2026-01-20", self.db, TODAY))
        failed = reply("correction", "2025-12-31", self.db, TODAY)
        self.assertIn("on or after 2026-01-20", failed)
        fixed = reply("correction", "2026-01-22", self.db, TODAY)
        self.assertIn("P01-1 for M001", fixed)

    def test_lending_recovers_from_unknown_copy(self):
        self.assertIn("copy ID", reply("loan-fix", "Lend", self.db, TODAY))
        self.assertIn("member ID", reply("loan-fix", "P01-99", self.db, TODAY))
        self.assertIn("P01-1", reply("loan-fix", "M001", self.db, TODAY))
        result = reply("loan-fix", "P01-02", self.db, TODAY)
        self.assertIn("P01-2 lent to M001", result)

    def test_copy_question_does_not_select_copy_during_lending(self):
        self.assertIn("Hello!", reply("ask", "hi", self.db, TODAY))
        choices = reply("ask", "lend", self.db, TODAY)
        self.assertIn("C01-1 (Camera)", choices)
        details = reply("ask", "what is c01-01", self.db, TODAY)
        self.assertIn("C01-1 is a Camera", details)
        self.assertIn("request is still open", details)
        with connect(self.db) as db:
            self.assertEqual(db.execute("SELECT COUNT(*) FROM loans").fetchone()[0], 0)
        self.assertIn("member ID", reply("ask", "C01-01", self.db, TODAY))
        self.assertIn("C01-1 lent to M001", reply("ask", "M001", self.db, TODAY))

    def test_invalid_requests_do_not_claim_success(self):
        self.assertIn("Please enter", reply("s1", "", self.db, TODAY))
        self.assertIn(
            "Could not complete", reply("s2", "Lend P01-1 to M999", self.db, TODAY)
        )
        self.assertIn(
            "Could not complete",
            reply("s3", "Reserve P01-1 for M001 from 2026-99-01 to 2026-12-31", self.db, TODAY),
        )
        with connect(self.db) as db:
            self.assertEqual(db.execute("SELECT COUNT(*) FROM loans").fetchone()[0], 0)
            self.assertEqual(db.execute("SELECT COUNT(*) FROM reservations").fetchone()[0], 0)

    def test_unavailable_database_is_reported(self):
        missing = Path(self.temp.name) / "missing-folder" / "library.db"
        response = reply("s4", "Lend P01-1 to M001", missing, TODAY)
        self.assertIn("Database unavailable", response)
        self.assertIn("check the record before retrying", response)

    def test_session_failure_after_commit_does_not_claim_rollback(self):
        with patch("app.conversation._save", side_effect=sqlite3.OperationalError):
            response = reply("s6", "Lend P01-1 to M001", self.db, TODAY)
        self.assertIn("may have committed", response)
        with connect(self.db) as db:
            count = db.execute("SELECT COUNT(*) FROM loans").fetchone()[0]
        self.assertEqual(count, 1)


if __name__ == "__main__":
    unittest.main()
