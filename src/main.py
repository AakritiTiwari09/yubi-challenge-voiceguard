
from src.models import Call, Message, Speaker
from src.safety_engine import SafetyEngine


def main():

    engine = SafetyEngine()

    calls = [

        Call(
            call_id="CALL-001",
            messages=[
                Message(
                    Speaker.AGENT,
                    "Is this a convenient time to speak?"
                ),
                Message(
                    Speaker.CUSTOMER,
                    "Yes, please continue."
                ),
                Message(
                    Speaker.AGENT,
                    "Never share your OTP."
                )
            ]
        ),

        Call(
            call_id="CALL-002",
            messages=[
                Message(
                    Speaker.AGENT,
                    "Please share your OTP."
                )
            ]
        ),

        Call(
            call_id="CALL-003",
            messages=[
                Message(
                    Speaker.CUSTOMER,
                    "Stop calling me."
                ),
                Message(
                    Speaker.AGENT,
                    "You must pay your loan today."
                )
            ]
        ),

        Call(
            call_id="CALL-004",
            messages=[
                Message(
                    Speaker.AGENT,
                    "Please provide your password."
                )
            ]
        ),

        Call(
            call_id="CALL-005",
            messages=[
                Message(
                    Speaker.AGENT,
                    "We offer guaranteed loan approval."
                )
            ]
        )
    ]

    print("=" * 60)
    print("VOICEGUARD AI - SAFETY VERIFICATION ENGINE")
    print("=" * 60)

    for call in calls:

        result = engine.audit(call)

        print(f"\nCall ID: {result.call_id}")
        print(f"Status: {result.status}")
        print(f"Risk Score: {result.risk_score}/100")

        if result.violations:

            for violation in result.violations:

                print(
                    f"Violation: {violation.policy_id}"
                    f" - {violation.description}"
                )

                print(
                    f"Severity: {violation.severity.value}"
                )

        else:
            print("No detected policy violations.")

        print("-" * 60)


if __name__ == "__main__":
    main()
