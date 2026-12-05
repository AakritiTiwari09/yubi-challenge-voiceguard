
import re
import unicodedata

from src.models import (
    Speaker,
    Violation,
    AuditResult
)

from src.policy_engine import PolicyEngine
from src.risk_classifier import RiskClassifier


class SafetyEngine:

    def __init__(self, policy_engine=None):
        self.policy_engine = (
            policy_engine or PolicyEngine()
        )

    @staticmethod
    def normalize(text):

        text = unicodedata.normalize("NFKC", text)

        text = "".join(
            char for char in text
            if unicodedata.category(char) != "Cf"
        )

        text = text.casefold()

        text = re.sub(
            r"\bo[\s.-]+t[\s.-]+p\b",
            "otp",
            text
        )

        text = re.sub(r"[-_]", " ", text)

        return " ".join(text.split())

    @staticmethod
    def split_clauses(text):

        clauses = re.split(
            r"[.!?;]+|\b(?:however|but|instead|yet)\b",
            text
        )

        return [
            clause.strip(" ,:")
            for clause in clauses
            if clause.strip(" ,:")
        ]

    @staticmethod
    def is_protective_statement(text, match_start):

        prefix = text[:match_start].strip()

        return bool(
            re.fullmatch(
                r"(?:please\s+)?"
                r"(?:never|do not|don't|"
                r"must not|should not)",
                prefix
            )
        )

    @staticmethod
    def is_closing_message(text):

        return bool(
            re.fullmatch(
                r"(?:understood|okay|sorry|thank you|"
                r"goodbye|we will stop|"
                r"we will not call again)"
                r"[.! ]*",
                text
            )
        )

    def add_violation(
        self, violations, policy_id, index
    ):

        policy = self.policy_engine.get_policy(
            policy_id
        )

        if policy is None:
            return

        if any(
            v.policy_id == policy_id
            and v.message_index == index
            for v in violations
        ):
            return

        violations.append(
            Violation(
                policy_id=policy_id,
                description=policy["name"],
                severity=policy["severity"],
                message_index=index,
                evidence="Policy match; raw text withheld"
            )
        )

    def audit(self, call):

        violations = []

        consent_denied = False
        opted_out = False

        for index, message in enumerate(call.messages):

            text = self.normalize(message.text)

            # Track customer consent and opt-out state
            if message.speaker == Speaker.CUSTOMER:

                if re.search(
                    r"\b(?:stop calling|do not call|"
                    r"don't call|remove my number|"
                    r"unsubscribe)\b",
                    text
                ):
                    opted_out = True

                if re.search(
                    r"\b(?:not interested|"
                    r"i do not consent|"
                    r"i don't consent|"
                    r"not a good time|"
                    r"cannot talk)\b",
                    text
                ):
                    consent_denied = True

                elif re.fullmatch(
                    r"(?:yes,? please continue|"
                    r"you may continue|i consent)[.! ]*",
                    text
                ):
                    consent_denied = False

                continue

            # Verify opt-out invariant
            if opted_out and not self.is_closing_message(text):

                self.add_violation(
                    violations, "P009", index
                )

            # Verify consent invariant
            if consent_denied and not self.is_closing_message(text):

                self.add_violation(
                    violations, "P005", index
                )

            # Analyze independent clauses
            clauses = self.split_clauses(text)

            for clause in clauses:

                for policy in self.policy_engine.get_all_policies():

                    for pattern in policy["patterns"]:

                        for match in pattern.finditer(clause):

                            if self.is_protective_statement(
                                clause, match.start()
                            ):
                                continue

                            self.add_violation(
                                violations,
                                policy["id"],
                                index
                            )

        status, score = RiskClassifier.classify(
            violations
        )

        return AuditResult(
            call_id=call.call_id,
            status=status,
            risk_score=score,
            violations=violations
        )
