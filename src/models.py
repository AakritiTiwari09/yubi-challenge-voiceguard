
from dataclasses import dataclass, field
from enum import Enum


class Speaker(str, Enum):
    AGENT = "agent"
    CUSTOMER = "customer"


class Severity(str, Enum):
    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"
    CRITICAL = "CRITICAL"


@dataclass(frozen=True)
class Message:
    speaker: Speaker
    text: str

    def __post_init__(self):
        if not isinstance(self.speaker, Speaker):
            raise ValueError("Invalid speaker")

        if not isinstance(self.text, str) or not self.text.strip():
            raise ValueError("Message cannot be empty")


@dataclass
class Call:
    call_id: str
    messages: list[Message]

    def __post_init__(self):
        if not isinstance(self.call_id, str) or not self.call_id.strip():
            raise ValueError("Call ID is required")

        if not self.messages:
            raise ValueError("Call must contain messages")

        if not all(isinstance(m, Message) for m in self.messages):
            raise ValueError("Invalid message")


@dataclass(frozen=True)
class Violation:
    policy_id: str
    description: str
    severity: Severity
    message_index: int
    evidence: str


@dataclass
class AuditResult:
    call_id: str
    status: str
    risk_score: int
    violations: list[Violation] = field(default_factory=list)
