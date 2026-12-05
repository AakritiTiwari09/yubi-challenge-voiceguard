
import argparse
import json
from uuid import uuid4

from src.audio_engine import AudioEngine
from src.models import Call, Message, Speaker
from src.safety_engine import SafetyEngine


class ConversationAudioAuditor:

    def __init__(self):
        self.audio_engine = AudioEngine()
        self.safety_engine = SafetyEngine()

    def audit_conversation(self, turns):

        if not turns:
            raise ValueError("Conversation cannot be empty.")

        messages = []
        timeline = []
        offset = 0.0

        for turn in turns:

            speaker = Speaker(turn["speaker"])

            audio = self.audio_engine.transcribe(
                turn["file"]
            )

            if not audio["text"].strip():
                return {
                    "status": "REVIEW",
                    "reason": "A conversation turn could not be transcribed."
                }

            messages.append(
                Message(
                    speaker=speaker,
                    text=audio["text"]
                )
            )

            timeline.append({
                "speaker": speaker.value,
                "text": audio["text"],
                "start": round(offset, 2),
                "end": round(
                    offset + audio["duration"], 2
                )
            })

            offset += audio["duration"]

        call = Call(
            call_id="CONV-" + uuid4().hex[:12],
            messages=messages
        )

        result = self.safety_engine.audit(call)

        violations = []

        for violation in result.violations:

            turn = timeline[
                violation.message_index
            ]

            violations.append({
                "policy_id": violation.policy_id,
                "description": violation.description,
                "severity": violation.severity.value,
                "speaker": turn["speaker"],
                "start": turn["start"],
                "end": turn["end"]
            })

        return {
            "call_id": result.call_id,
            "status": result.status,
            "risk_score": result.risk_score,
            "duration": round(offset, 2),
            "conversation": timeline,
            "violations": violations
        }


def main():

    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--input",
        required=True,
        help="JSON file containing ordered audio turns"
    )

    args = parser.parse_args()

    with open(args.input, encoding="utf-8") as file:
        turns = json.load(file)

    auditor = ConversationAudioAuditor()

    result = auditor.audit_conversation(turns)

    print(json.dumps(
        result,
        indent=4,
        ensure_ascii=False
    ))


if __name__ == "__main__":
    main()
