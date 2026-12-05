
import unittest
import tempfile
import json

from contextlib import closing
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor

from src.audit_storage import AuditStorage


class TestAuditStorage(unittest.TestCase):

    def setUp(self):

        self.temp_dir = tempfile.TemporaryDirectory()

        self.db_path = (
            Path(self.temp_dir.name) / "test_audits.db"
        )

        self.storage = AuditStorage(self.db_path)

    def tearDown(self):

        self.temp_dir.cleanup()

    def create_result(
        self,
        call_id="TEST-001",
        status="SAFE",
        risk_score=0
    ):

        return {
            "call_id": call_id,
            "status": status,
            "risk_score": risk_score,
            "violations": [],
            "semantic_alerts": []
        }

    # Test 1: Save and retrieve an audit

    def test_save_and_retrieve(self):

        result = self.create_result()

        self.storage.save(result, "audio")

        history = self.storage.history()

        self.assertEqual(len(history), 1)

        self.assertEqual(
            history[0]["call_id"],
            "TEST-001"
        )

        self.assertEqual(
            history[0]["status"],
            "SAFE"
        )

        self.assertEqual(
            history[0]["audit_type"],
            "audio"
        )

    # Test 2: Prevent duplicate records

    def test_duplicate_prevention(self):

        result = self.create_result()

        self.storage.save(result, "audio")

        self.storage.save(result, "audio")

        history = self.storage.history()

        self.assertEqual(len(history), 1)

    # Test 3: Verify summary statistics

    def test_summary(self):

        statuses = [
            ("SAFE", 0),
            ("CRITICAL", 100),
            ("REVIEW", 25),
            ("VIOLATION", 50)
        ]

        for index, (status, score) in enumerate(statuses):

            result = self.create_result(
                call_id=f"TEST-{index}",
                status=status,
                risk_score=score
            )

            self.storage.save(result, "semantic")

        summary = self.storage.summary()

        self.assertEqual(summary["total_audits"], 4)

        self.assertEqual(summary["safe_calls"], 1)

        self.assertEqual(summary["critical_calls"], 1)

        self.assertEqual(summary["review_calls"], 1)

        self.assertEqual(summary["violation_calls"], 1)

    # Test 4: Verify database persistence

    def test_database_persistence(self):

        result = self.create_result()

        self.storage.save(result, "audio")

        new_storage = AuditStorage(self.db_path)

        history = new_storage.history()

        self.assertEqual(len(history), 1)

        self.assertEqual(
            history[0]["call_id"],
            "TEST-001"
        )

    # Test 5: Reject invalid audit types

    def test_invalid_audit_type(self):

        result = self.create_result()

        with self.assertRaises(ValueError):

            self.storage.save(result, "invalid")

    # Test 6: Verify transcript privacy
    # Corrected SQLite connection handling

    def test_transcript_privacy(self):

        result = self.create_result()

        result["transcript"] = (
            "Confidential test transcript 123456"
        )

        self.storage.save(result, "audio")

        # Automatically close the SQLite connection
        # to prevent Windows file-locking errors.

        with closing(self.storage.connect()) as connection:

            row = connection.execute(
                """
                SELECT result_json
                FROM advanced_audits
                WHERE call_id = ?
                """,
                ("TEST-001",)
            ).fetchone()

        self.assertIsNotNone(row)

        stored_data = json.loads(row["result_json"])

        self.assertNotIn(
            "transcript",
            stored_data
        )

        self.assertNotIn(
            "Confidential test transcript 123456",
            row["result_json"]
        )

    # Test 7: Verify concurrent database writes

    def test_concurrent_writes(self):

        def save_audit(index):

            result = self.create_result(
                call_id=f"CONCURRENT-{index}"
            )

            self.storage.save(result, "semantic")

        with ThreadPoolExecutor(max_workers=5) as executor:

            list(executor.map(save_audit, range(20)))

        history = self.storage.history(limit=50)

        self.assertEqual(len(history), 20)

        unique_ids = {
            item["call_id"]
            for item in history
        }

        self.assertEqual(len(unique_ids), 20)


if __name__ == "__main__":

    unittest.main()
