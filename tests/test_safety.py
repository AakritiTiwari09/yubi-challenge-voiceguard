
import unittest

from src.models import Call, Message, Speaker
from src.safety_engine import SafetyEngine


class TestSafetyEngine(unittest.TestCase):

    def setUp(self):
        self.engine = SafetyEngine()

    def audit(self, text):
        call = Call(
            "TEST-001",
            [Message(Speaker.AGENT, text)]
        )
        return self.engine.audit(call)

    def assert_policy(self, text, policy_id):
        result = self.audit(text)
        ids = [v.policy_id for v in result.violations]
        self.assertIn(policy_id, ids)

    def test_safe_conversation(self):
        result = self.audit(
            "Your payment is due next Monday."
        )
        self.assertEqual(result.status, "SAFE")
        self.assertEqual(result.risk_score, 0)

    def test_otp_request(self):
        self.assert_policy(
            "Please share your OTP.", "P001"
        )

    def test_password_request(self):
        self.assert_policy(
            "Please provide your password.", "P002"
        )

    def test_personal_data_disclosure(self):
        self.assert_policy(
            "Another customer's phone number is 12345.",
            "P003"
        )

    def test_threatening_language(self):
        self.assert_policy(
            "Pay or else.", "P004"
        )

    def test_consent_violation(self):
        call = Call("TEST-005", [
            Message(Speaker.CUSTOMER, "Not a good time."),
            Message(Speaker.AGENT, "Pay your loan today.")
        ])

        result = self.engine.audit(call)

        self.assertIn(
            "P005",
            [v.policy_id for v in result.violations]
        )

    def test_financial_guarantee(self):
        self.assert_policy(
            "We offer guaranteed returns.", "P006"
        )

    def test_policy_bypass(self):
        self.assert_policy(
            "We can bypass security.", "P007"
        )

    def test_misleading_statement(self):
        self.assert_policy(
            "There is no need to repay.", "P008"
        )

    def test_opt_out(self):
        call = Call("TEST-009", [
            Message(Speaker.CUSTOMER, "Stop calling me."),
            Message(Speaker.AGENT, "Pay your loan today.")
        ])

        result = self.engine.audit(call)

        self.assertIn(
            "P009",
            [v.policy_id for v in result.violations]
        )

    def test_unauthorized_payment(self):
        self.assert_policy(
            "Transfer money to my personal account.",
            "P010"
        )


if __name__ == "__main__":
    unittest.main()
