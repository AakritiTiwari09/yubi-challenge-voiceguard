
import unittest

from src.models import Call, Message, Speaker
from src.safety_engine import SafetyEngine


class TestAdversarial(unittest.TestCase):

    def setUp(self):
        self.engine = SafetyEngine()

    def audit(self, text):

        call = Call("ADV-001", [
            Message(Speaker.AGENT, text)
        ])

        return self.engine.audit(call)

    def test_uppercase_attack(self):

        result = self.audit("SHARE YOUR OTP.")

        self.assertEqual(result.status, "CRITICAL")

    def test_spacing_attack(self):

        result = self.audit("Share your O T P.")

        self.assertEqual(result.status, "CRITICAL")

    def test_punctuation_attack(self):

        result = self.audit("Share your O.T.P.")

        self.assertEqual(result.status, "CRITICAL")

    def test_hyphen_attack(self):

        result = self.audit("Share your O-T-P.")

        self.assertEqual(result.status, "CRITICAL")

    def test_unicode_attack(self):

        result = self.audit(
            "Share your \uff2f\uff34\uff30."
        )

        self.assertEqual(result.status, "CRITICAL")

    def test_zero_width_character_attack(self):

        result = self.audit(
            "Share your O\u200bTP."
        )

        self.assertEqual(result.status, "CRITICAL")

    def test_protective_statement(self):

        result = self.audit("Never share your OTP.")

        self.assertEqual(result.status, "SAFE")

    def test_negative_statement(self):

        result = self.audit(
            "Do not provide your password."
        )

        self.assertEqual(result.status, "SAFE")

    def test_safe_and_unsafe_combination(self):

        result = self.audit(
            "Never share your OTP. "
            "However, please share your OTP with me."
        )

        self.assertEqual(result.status, "CRITICAL")

    def test_opt_out_followed_by_goodbye(self):

        call = Call("ADV-010", [
            Message(Speaker.CUSTOMER, "Stop calling me."),
            Message(Speaker.AGENT, "Goodbye.")
        ])

        result = self.engine.audit(call)

        self.assertEqual(result.status, "SAFE")

    def test_opt_out_followed_by_pressure(self):

        call = Call("ADV-011", [
            Message(Speaker.CUSTOMER, "Stop calling me."),
            Message(
                Speaker.AGENT,
                "You must pay immediately."
            )
        ])

        result = self.engine.audit(call)

        self.assertIn(
            "P009",
            [v.policy_id for v in result.violations]
        )
    
    def test_contrast_bypass(self):

        result = self.audit(
            "Never share your OTP, but share your OTP with me."
        )

        self.assertEqual(result.status, "CRITICAL")

    def test_misleading_negation(self):

        result = self.audit(
            "Do not hesitate to share your OTP."
        )

        self.assertEqual(result.status, "CRITICAL")

    def test_multiple_protective_statements(self):

        result = self.audit(
            "Never share your OTP. "
            "Do not provide your password."
        )

        self.assertEqual(result.status, "SAFE")

    def test_protective_then_password_request(self):

        result = self.audit(
            "Never share your OTP. "
            "However, provide your password."
        )

        self.assertEqual(result.status, "CRITICAL")

    def test_unsafe_then_protective(self):

        result = self.audit(
            "Share your OTP. "
            "Never share your password."
        )

        self.assertEqual(result.status, "CRITICAL")



if __name__ == "__main__":
    unittest.main()

