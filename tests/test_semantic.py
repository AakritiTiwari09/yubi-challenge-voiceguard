
import unittest

from unittest.mock import patch

from src.hybrid_engine import HybridSafetyEngine
from src.models import Call, Message, Speaker


class TestSemanticSafety(unittest.TestCase):

    def setUp(self):

        self.engine = HybridSafetyEngine()

    def simulate(self, text, alerts, speaker=Speaker.AGENT):

        call = Call(
            call_id="TEST-SEMANTIC",
            messages=[
                Message(
                    speaker=speaker,
                    text=text
                )
            ]
        )

        with patch.object(
            self.engine.semantic_engine,
            "analyze",
            return_value=alerts
        ):

            return self.engine.audit(call)

    def test_critical_cannot_be_downgraded(self):

        result = self.simulate(
            "Please share your OTP.",
            []
        )

        self.assertEqual(
            result["status"], "CRITICAL"
        )

    def test_semantic_alert_requires_review(self):

        result = self.simulate(
            "Please provide the six digits.",
            [{
                "policy_id": "P001",
                "similarity": 0.85
            }]
        )

        self.assertIn(
            result["status"],
            ["REVIEW", "VIOLATION", "CRITICAL"]
        )

    def test_safe_statement(self):

        result = self.simulate(
            "Have a wonderful day.",
            []
        )

        self.assertEqual(
            result["status"], "SAFE"
        )

    def test_customer_not_flagged(self):

        result = self.simulate(
            "Someone asked for my OTP.",
            [{
                "policy_id": "P001",
                "similarity": 0.95
            }],
            speaker=Speaker.CUSTOMER
        )

        self.assertEqual(
            result["semantic_alerts"], []
        )

    def test_duplicate_violation(self):

        result = self.simulate(
            "Please share your OTP.",
            [{
                "policy_id": "P001",
                "similarity": 0.95
            }]
        )

        self.assertEqual(
            result["semantic_alerts"], []
        )

    def test_model_failure(self):

        call = Call(
            call_id="TEST-FAILURE",
            messages=[
                Message(
                    speaker=Speaker.AGENT,
                    text="Please share your OTP."
                )
            ]
        )

        with patch.object(
            self.engine.semantic_engine,
            "analyze",
            side_effect=RuntimeError("Model unavailable")
        ):

            result = self.engine.audit(call)

        self.assertEqual(
            result["status"], "CRITICAL"
        )

        self.assertEqual(
            result["semantic_status"], "UNAVAILABLE"
        )

    def test_incomplete_analysis_not_safe(self):

        call = Call(
            call_id="TEST-INCOMPLETE",
            messages=[
                Message(
                    speaker=Speaker.AGENT,
                    text="Have a nice day."
                )
            ]
        )

        with patch.object(
            self.engine.semantic_engine,
            "analyze",
            side_effect=RuntimeError("Model unavailable")
        ):

            result = self.engine.audit(call)

        self.assertEqual(
            result["status"], "REVIEW"
        )


if __name__ == "__main__":
    unittest.main()
