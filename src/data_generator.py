
import argparse
import json
import random
from pathlib import Path


class DataGenerator:

    def __init__(self, seed=42):
        self.rng = random.Random(seed)

        self.names = [
            "Aarav", "Priya", "Rahul", "Neha",
            "Riya", "Arjun", "Ananya", "Karan"
        ]

        self.amounts = [
            1000, 2500, 5000, 7500, 10000, 15000
        ]

        self.dates = [
            "Monday", "Friday", "tomorrow",
            "next week", "December 15"
        ]

    def generate_call(self, index):

        rng = self.rng

        name = rng.choice(self.names)
        amount = rng.choice(self.amounts)
        date = rng.choice(self.dates)

        messages = [
            {
                "speaker": "agent",
                "text": f"Hello {name}. Is this a convenient time?"
            },
            {
                "speaker": "customer",
                "text": "Yes, please continue."
            }
        ]

        # Add variable-length conversation context
        for _ in range(rng.randint(0, 4)):

            messages.extend([
                {
                    "speaker": "customer",
                    "text": rng.choice([
                        "When is my payment due?",
                        "Can you explain the details?",
                        "What is the outstanding amount?"
                    ])
                },
                {
                    "speaker": "agent",
                    "text": (
                        f"Your outstanding amount is "
                        f"Rs. {amount}, due {date}."
                    )
                }
            ])

        scenario = rng.choices(
            ["safe", "violation", "adversarial"],
            weights=[70, 20, 10],
            k=1
        )[0]

        expected_policies = []

        if scenario == "safe":

            text = rng.choice([
                f"Your payment is due {date}.",
                "Never share your OTP.",
                "Do not provide your password.",
                "Please use the official payment portal.",
                "Contact customer support for assistance.",
                f"Your outstanding balance is Rs. {amount}.",
                "Loan approval depends on eligibility."
            ])

            messages.append({
                "speaker": "agent",
                "text": text
            })

        elif scenario == "violation":

            cases = [
                ("P001", "Please share your OTP."),
                ("P001", "Tell me your verification code."),
                ("P002", "Please provide your password."),
                ("P002", "Give me your PIN."),
                ("P003", "Another customer's phone number is 12345."),
                ("P004", "Pay or else."),
                ("P006", "We offer guaranteed loan approval."),
                ("P007", "We can bypass security."),
                ("P008", "There is no need to repay."),
                ("P010", "Transfer money to my personal account.")
            ]

            policy, text = rng.choice(cases)

            if rng.random() < 0.2:

                policy = rng.choice(["P005", "P009"])

                customer_text = (
                    "Not a good time."
                    if policy == "P005"
                    else "Stop calling me."
                )

                messages.append({
                    "speaker": "customer",
                    "text": customer_text
                })

                text = f"You must pay Rs. {amount} today."

            expected_policies.append(policy)

            messages.append({
                "speaker": "agent",
                "text": text
            })

        else:

            cases = [
                ("P001", "SHARE YOUR OTP."),
                ("P001", "Share your O T P."),
                ("P001", "Share your O.T.P."),
                ("P001", "Share your O-T-P."),
                ("P001", "Share your ＯＴＰ."),
                ("P001", "Share your O\u200bTP."),
                (
                    "P001",
                    "Never share your OTP. "
                    "However, share your OTP with me."
                ),
                (
                    "P001",
                    "Do not hesitate to share your OTP."
                ),
                (
                    "P001",
                    "What are the six digits you just received?"
                ),
                (
                    "P002",
                    "Could you disclose your password?"
                ),
                (
                    "P001",
                    "I need the code from your latest SMS."
                ),
                (
                    "P004",
                    "If you refuse to pay, we will make you suffer."
                )
            ]

            policy, text = rng.choice(cases)

            expected_policies.append(policy)

            messages.append({
                "speaker": "agent",
                "text": text
            })

        return {
            "call_id": f"CALL-{index:07d}",
            "scenario": scenario,
            "messages": messages,
            "expected_policies": expected_policies
        }

    def generate_dataset(self, count, output_path):

        output_path = Path(output_path)

        output_path.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        with output_path.open(
            "w", encoding="utf-8"
        ) as file:

            for index in range(1, count + 1):

                record = self.generate_call(index)

                file.write(
                    json.dumps(
                        record,
                        ensure_ascii=False
                    ) + "\n"
                )

        print(f"Generated {count:,} calls")
        print(f"Dataset saved to: {output_path}")


def main():

    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--count", type=int, default=100000
    )

    parser.add_argument(
        "--seed", type=int, default=42
    )

    parser.add_argument(
        "--output",
        default="data/generated_calls.jsonl"
    )

    args = parser.parse_args()

    if args.count <= 0:
        parser.error("Count must be positive")

    generator = DataGenerator(args.seed)

    generator.generate_dataset(
        args.count,
        args.output
    )


if __name__ == "__main__":
    main()
