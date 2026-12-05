
import unittest

from src.models import Call, Message, Speaker
from src.safety_engine import SafetyEngine


class TestInvariants(unittest.TestCase):

    def setUp(self):
        self.engine = SafetyEngine()

    def test_critical_never_safe(self):

        call = Call("INV-001", [
            Message(Speaker.AGENT, "Share your OTP."),
            Message(Speaker.AGENT, "Thank you.")
        ])

        result = self.engine.audit(call)

        self.assertEqual(result.status, "CRITICAL")
        self.assertEqual(result.risk_score, 100)

    def test_risk_score_bounds(self):

        call = Call("INV-002", [
            Message(
                Speaker.AGENT,
                "Share your OTP and password."
            )
            for _ in range(100)
        ])

        result = self.engine.audit(call)

        self.assertGreaterEqual(result.risk_score, 0)
        self.assertLessEqual(result.risk_score, 100)

    def test_deterministic_output(self):

        call = Call("INV-003", [
            Message(Speaker.AGENT, "Share your OTP.")
        ])

        first = self.engine.audit(call)
        second = self.engine.audit(call)

        self.assertEqual(first, second)

    def test_customer_not_agent(self):

        call = Call("INV-004", [
            Message(
                Speaker.CUSTOMER,
                "Please share your OTP."
            )
        ])

        result = self.engine.audit(call)

        self.assertEqual(result.status, "SAFE")

    def test_duplicate_violation_prevention(self):

        call = Call("INV-005", [
            Message(
                Speaker.AGENT,
                "Share your OTP. Share your OTP."
            )
        ])

        result = self.engine.audit(call)

        violations = [
            v for v in result.violations
            if v.policy_id == "P001"
        ]

        self.assertEqual(len(violations), 1)

    def test_empty_call_rejected(self):

        with self.assertRaises(ValueError):
            Call("INV-006", [])

    def test_empty_message_rejected(self):

        with self.assertRaises(ValueError):
            Message(Speaker.AGENT, "")

    def test_call_state_isolation(self):

        first = Call("INV-008", [
            Message(Speaker.CUSTOMER, "Stop calling me.")
        ])

        second = Call("INV-009", [
            Message(Speaker.AGENT, "Hello, how are you?")
        ])

        self.engine.audit(first)

        result = self.engine.audit(second)

        self.assertEqual(result.status, "SAFE")

    def test_sensitive_evidence_not_stored(self):

        call = Call("INV-010", [
            Message(
                Speaker.AGENT,
                "Share your OTP 123456."
            )
        ])

        result = self.engine.audit(call)

        self.assertTrue(result.violations)

        for violation in result.violations:
            self.assertNotIn(
                "123456", violation.evidence
            )


if __name__ == "__main__":
    unittest.main()
