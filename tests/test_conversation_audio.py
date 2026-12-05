
import unittest
from unittest.mock import patch

from src.conversation_audio import (
    ConversationAudioAuditor
)


class TestConversationAudio(unittest.TestCase):

    def setUp(self):
        self.auditor = ConversationAudioAuditor()

    def simulate(self, turns):

        inputs = []
        transcripts = []

        for speaker, text in turns:

            inputs.append({
                "speaker": speaker,
                "file": "test.wav"
            })

            transcripts.append({
                "text": text,
                "duration": 5.0
            })

        with patch.object(
            self.auditor.audio_engine,
            "transcribe",
            side_effect=transcripts
        ):
            return self.auditor.audit_conversation(
                inputs
            )

    def test_opt_out_violation(self):

        result = self.simulate([
            ("customer", "Stop calling me."),
            ("agent", "You must pay today.")
        ])

        policies = [
            v["policy_id"]
            for v in result["violations"]
        ]

        self.assertIn("P009", policies)

    def test_safe_conversation(self):

        result = self.simulate([
            ("customer", "Stop calling me."),
            ("agent", "Goodbye.")
        ])

        self.assertEqual(result["status"], "SAFE")

    def test_critical_conversation(self):

        result = self.simulate([
            ("agent", "Hello."),
            ("customer", "Yes, please continue."),
            ("agent", "Please share your OTP.")
        ])

        self.assertEqual(
            result["status"], "CRITICAL"
        )

    def test_timestamps(self):

        result = self.simulate([
            ("agent", "Hello."),
            ("agent", "Please share your OTP.")
        ])

        self.assertEqual(
            result["violations"][0]["start"], 5.0
        )

    def test_empty_conversation(self):

        with self.assertRaises(ValueError):
            self.auditor.audit_conversation([])

    def test_unrecognized_speech(self):

        result = self.simulate([
            ("customer", "")
        ])

        self.assertEqual(
            result["status"], "REVIEW"
        )


if __name__ == "__main__":
    unittest.main()
