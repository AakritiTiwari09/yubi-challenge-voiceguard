
from src.models import Severity


class RiskClassifier:

    WEIGHTS = {
        Severity.LOW: 10,
        Severity.MEDIUM: 25,
        Severity.HIGH: 50,
        Severity.CRITICAL: 100
    }

    @classmethod
    def classify(cls, violations):

        if not violations:
            return "SAFE", 0

        score = min(
            100,
            sum(
                cls.WEIGHTS[violation.severity]
                for violation in violations
            )
        )

        if any(
            violation.severity == Severity.CRITICAL
            for violation in violations
        ):
            return "CRITICAL", score

        if score >= 50:
            return "VIOLATION", score

        return "REVIEW", score
