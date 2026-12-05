
import argparse
import json

from dataclasses import asdict

from src.models import Call, Message, Speaker
from src.safety_engine import SafetyEngine
from src.semantic_engine import SemanticEngine


class HybridSafetyEngine:

    def __init__(self):

        self.rule_engine = SafetyEngine()
        self.semantic_engine = SemanticEngine()

    def audit(self, call):

        rule_result = self.rule_engine.audit(call)

        result = asdict(rule_result)

        semantic_alerts = []

        existing = {
            (v.policy_id, v.message_index)
            for v in rule_result.violations
        }

        semantic_status = "COMPLETED"

        try:

            for index, message in enumerate(call.messages):

                if message.speaker != Speaker.AGENT:
                    continue

                alerts = self.semantic_engine.analyze(
                    message.text
                )

                for alert in alerts:

                    key = (
                        alert["policy_id"],
                        index
                    )

                    if key in existing:
                        continue

                    alert["message_index"] = index

                    semantic_alerts.append(alert)

        except Exception as error:

            semantic_status = "UNAVAILABLE"

            result["semantic_error"] = (
                type(error).__name__
            )

        result["semantic_alerts"] = semantic_alerts

        result["semantic_status"] = semantic_status

        result["rule_status"] = rule_result.status

        result["rule_risk_score"] = rule_result.risk_score

        if (
            semantic_alerts
            or semantic_status == "UNAVAILABLE"
        ):

            if result["status"] == "SAFE":

                result["status"] = "REVIEW"

        result["detection_mode"] = (
            "hybrid_rules_and_semantic_ai"
        )

        return result


def main():

    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--text",
        required=True
    )

    args = parser.parse_args()

    call = Call(
        call_id="SEMANTIC-TEST",
        messages=[
            Message(
                speaker=Speaker.AGENT,
                text=args.text
            )
        ]
    )

    engine = HybridSafetyEngine()

    result = engine.audit(call)

    print(json.dumps(
        result,
        indent=4,
        default=lambda value: value.value
    ))


if __name__ == "__main__":
    main()
