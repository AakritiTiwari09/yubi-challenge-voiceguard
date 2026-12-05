
import unittest
import tempfile

from pathlib import Path

from src.database import AuditDatabase
from src.models import Call, Message, Speaker
from src.safety_engine import SafetyEngine


class TestDatabase(unittest.TestCase):

    def setUp(self):

        self.temp = tempfile.TemporaryDirectory()

        self.addCleanup(self.temp.cleanup)

        self.db = AuditDatabase(
            Path(self.temp.name) / "test.db"
        )

        self.engine = SafetyEngine()

    def make_result(self, text):

        return self.engine.audit(
            Call(
                "DB-001",
                [Message(Speaker.AGENT, text)]
            )
        )

    def test_store_critical_result(self):

        result = self.make_result(
            "Share your OTP."
        )

        self.db.save_result(result)

        summary = self.db.get_summary()

        self.assertEqual(summary["CRITICAL"], 1)
        self.assertEqual(summary["total"], 1)

    def test_duplicate_call_prevention(self):

        result = self.make_result(
            "Share your OTP."
        )

        self.db.save_result(result)
        self.db.save_result(result)

        self.assertEqual(
            self.db.get_summary()["total"], 1
        )

        self.assertEqual(
            len(self.db.get_recent_violations()), 1
        )

    def test_result_replacement(self):

        self.db.save_result(
            self.make_result("Share your OTP.")
        )

        self.db.save_result(
            self.make_result("Never share your OTP.")
        )

        self.assertEqual(
            self.db.get_summary()["SAFE"], 1
        )

        self.assertEqual(
            self.db.get_recent_violations(), []
        )

    def test_empty_database(self):

        self.assertEqual(
            self.db.get_summary()["total"], 0
        )


if __name__ == "__main__":
    unittest.main()
