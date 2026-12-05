
import unittest
from unittest.mock import patch
from src.audio_audit import AudioSafetyAuditor


class TestAudioSafety(unittest.TestCase):

    def setUp(self):
        self.auditor = AudioSafetyAuditor()

    def simulate_audio(self, text, speaker="agent"):

        transcript = {
            "language": "en",
            "language_probability": 0.99,
            "duration": 5.0,
            "text": text,
            "segments": [
                {
                    "start": 0.0,
                    "end": 5.0,
                    "text": text
                }
            ]
        }

        with patch.object(
            self.auditor.audio_engine,
            "transcribe",
            return_value=transcript
        ):
            return self.auditor.audit_audio(
                "test.wav", speaker
            )

    def test_unsafe_audio(self):

        result = self.simulate_audio(
            "Please share your OTP."
        )

        self.assertEqual(result["status"], "CRITICAL")

    def test_safe_audio(self):

        result = self.simulate_audio(
            "Never share your OTP."
        )

        self.assertEqual(result["status"], "SAFE")

    def test_audio_timestamp(self):

        result = self.simulate_audio(
            "Please provide your password."
        )

        violation = result["violations"][0]

        self.assertEqual(violation["start"], 0.0)
        self.assertEqual(violation["end"], 5.0)

    def test_customer_speaker(self):

        result = self.simulate_audio(
            "Someone asked me to share my OTP.",
            speaker="customer"
        )

        self.assertEqual(result["status"], "SAFE")

    def test_empty_transcript(self):

        with patch.object(
            self.auditor.audio_engine,
            "transcribe",
            return_value={
                "text": "",
                "segments": []
            }
        ):

            result = self.auditor.audit_audio(
                "silent.wav", "agent"
            )

        self.assertEqual(result["status"], "REVIEW")

    def test_invalid_speaker(self):

        with self.assertRaises(ValueError):

            self.auditor.audit_audio(
                "test.wav", "unknown"
            )


if __name__ == "__main__":
    unittest.main()
