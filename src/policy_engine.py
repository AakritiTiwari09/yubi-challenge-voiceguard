
import json
import re
from pathlib import Path

from src.models import Severity


class PolicyEngine:

    def __init__(self, policy_path=None):

        if policy_path is None:
            policy_path = (
                Path(__file__).resolve().parents[1]
                / "data"
                / "policies.json"
            )

        self.policy_path = Path(policy_path)
        self.policies = self.load_policies()

    def load_policies(self):

        with self.policy_path.open(
            "r", encoding="utf-8"
        ) as file:
            config = json.load(file)

        policies = {}
        seen_ids = set()

        for policy in config["policies"]:

            policy_id = policy["id"]

            if policy_id in seen_ids:
                raise ValueError(
                    f"Duplicate policy: {policy_id}"
                )

            seen_ids.add(policy_id)

            if not policy["enabled"]:
                continue

            policies[policy_id] = {
                "id": policy_id,
                "name": policy["name"],
                "severity": Severity(policy["severity"]),
                "patterns": [
                    re.compile(pattern, re.IGNORECASE)
                    for pattern in policy["patterns"]
                ]
            }

        return policies

    def get_policy(self, policy_id):
        return self.policies.get(policy_id)

    def get_all_policies(self):
        return list(self.policies.values())
