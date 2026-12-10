"""HTTP/UI integration checks; all application data stays in a temporary DB."""

import tempfile
import unittest
from functools import partial
from pathlib import Path
from unittest.mock import patch

from app.conversation import reply
from app.database import seed_demo
from app.library import list_inventory

try:
    from fastapi.testclient import TestClient
    from app.main import app
except (ImportError, RuntimeError):
    TestClient = None


@unittest.skipIf(TestClient is None, "Optional web tests require FastAPI and httpx")
class WebTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.db = Path(self.temp.name) / "web.db"
        for name, replacement in (
            ("seed_demo", partial(seed_demo, self.db)),
            ("reply", partial(reply, path=self.db)),
            ("list_inventory", partial(list_inventory, path=self.db)),
        ):
            patcher = patch(f"app.main.{name}", replacement)
            patcher.start()
            self.addCleanup(patcher.stop)
        self.client = TestClient(app)
        self.client.__enter__()
        self.addCleanup(self.client.__exit__, None, None, None)

    def test_home_and_assets_are_served(self):
        response = self.client.get("/")
        self.assertEqual(response.status_code, 200)
        self.assertIn('id="chat-form"', response.text)
        self.assertIn('id="inventory-list"', response.text)
        for asset in ("styles.css", "app.js"):
            with self.subTest(asset=asset):
                self.assertEqual(self.client.get(f"/static/{asset}").status_code, 200)

    def test_chat_flow_updates_inventory_and_isolates_sessions(self):
        def chat(message, session="browser-one"):
            response = self.client.post("/chat", json={"session_id": session, "message": message})
            self.assertEqual(response.status_code, 200)
            return response.json()["reply"]

        self.assertEqual(self.client.get("/inventory").json()["Camera"]["available"], 2)
        self.assertIn("copy ID", chat("I want to lend equipment"))
        self.assertIn("member ID", chat("C01-1"))
        # Another browser conversation must not inherit the pending loan.
        self.assertIn("Camera", chat("How many cameras are available?", "browser-two"))
        confirmation = chat("M001")
        self.assertIn("Loan 1 recorded: C01-1", confirmation)
        self.assertIn("Due ", confirmation)
        self.assertEqual(self.client.get("/inventory").json()["Camera"]["available"], 1)
        chat("Return C01-1 good")
        self.assertEqual(self.client.get("/inventory").json()["Camera"]["available"], 2)

    def test_invalid_dates_and_empty_messages_are_rejected(self):
        self.assertIn("error", self.client.get("/inventory?start=2027-02-02&end=2027-02-01").json())
        response = self.client.post("/chat", json={"session_id": "browser", "message": ""})
        self.assertEqual(response.status_code, 422)


if __name__ == "__main__":
    unittest.main()
