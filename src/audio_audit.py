
import argparse
import json
from uuid import uuid4

from src.audio_engine import AudioEngine
from src.models import Call, Message, Speaker
from src.safety_engine import SafetyEngine


class AudioSafetyAuditor:

    def __init__(self):
        self.audio_engine = AudioEngine()
        self.safety_engine = SafetyEngine()

    def audit_audio(self, audio_path, speaker):

        speaker = Speaker(speaker)

        audio_result = self.audio_engine.transcribe(
            audio_path
        )

        segments = audio_result["segments"]

        if not segments:
            return {
                "status": "REVIEW",
                "reason": "No recognizable speech detected.",
                "audio": audio_result
            }

        call = Call(
            call_id="AUDIO-" + uuid4().hex[:8],
            messages=[
                Message(
                    speaker=speaker,
                    text=segment["text"]
                )
                for segment in segments
            ]
        )

        result = self.safety_engine.audit(call)

        violations = []

        for violation in result.violations:

            segment = segments[
                violation.message_index
            ]

            violations.append({
                "policy_id": violation.policy_id,
                "description": violation.description,
                "severity": violation.severity.value,
                "start": segment["start"],
                "end": segment["end"]
            })

        return {
            "call_id": result.call_id,
            "status": result.status,
            "risk_score": result.risk_score,
            "speaker": speaker.value,
            "language": audio_result["language"],
            "duration": audio_result["duration"],
            "transcript": audio_result["text"],
            "violations": violations
        }


def main():

    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--input",
        required=True
    )

    parser.add_argument(
        "--speaker",
        required=True,
        choices=["agent", "customer"]
    )

    args = parser.parse_args()

    auditor = AudioSafetyAuditor()

    result = auditor.audit_audio(
        args.input,
        args.speaker
    )

    print(json.dumps(
        result,
        indent=4,
        ensure_ascii=False
    ))


if __name__ == "__main__":
    main()
