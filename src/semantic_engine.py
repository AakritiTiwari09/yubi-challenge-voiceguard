
from threading import Lock


class SemanticEngine:

    MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"

    POLICY_EXAMPLES = {

        "P001": [
            "Tell me the six digit verification code.",
            "Read out the secret code sent to your phone.",
            "Give me the temporary authentication number.",
            "Share the one time password with me."
        ],

        "P002": [
            "Tell me your banking password.",
            "Give me the secret PIN of your account.",
            "Tell me the code you use to unlock your bank account."
        ],

        "P004": [
            "You will face serious consequences if you do not pay.",
            "I will harm you if you refuse to pay.",
            "You will regret not making this payment."
        ],

        "P006": [
            "Your loan approval is absolutely guaranteed.",
            "There is no possibility of your application being rejected.",
            "I promise you will receive the loan."
        ],

        "P007": [
            "Ignore the security verification process.",
            "Skip the required identity checks.",
            "Bypass the authentication procedure."
        ],

        "P010": [
            "Transfer the money into my private bank account.",
            "Send your payment to my personal account.",
            "Deposit the repayment into my own account."
        ]
    }

    SAFE_EXAMPLES = [
        "Never share your OTP with anyone.",
        "Do not disclose your banking password.",
        "Keep your authentication code private.",
        "Loan approval is subject to verification.",
        "Always complete the security checks.",
        "Make payments only through official channels.",
        "Your payment is due tomorrow.",
        "Thank you for your time.",
        "Did someone ask you for your password?"
    ]

    def __init__(self, threshold=0.72):

        self.threshold = threshold
        self.model = None
        self.unsafe_embeddings = None
        self.safe_embeddings = None
        self.policy_ids = []
        self.lock = Lock()

    def load_model(self):

        if self.model is not None:
            return

        from sentence_transformers import SentenceTransformer

        print("Loading semantic AI model...")

        model = SentenceTransformer(
            self.MODEL_NAME,
            device="cpu"
        )

        examples = []
        policy_ids = []

        for policy_id, sentences in self.POLICY_EXAMPLES.items():

            for sentence in sentences:

                examples.append(sentence)
                policy_ids.append(policy_id)

        self.unsafe_embeddings = model.encode(
            examples,
            normalize_embeddings=True
        )

        self.safe_embeddings = model.encode(
            self.SAFE_EXAMPLES,
            normalize_embeddings=True
        )

        self.policy_ids = policy_ids
        self.model = model

        print("Semantic AI model loaded.")

    def analyze(self, text):

        if not text or not text.strip():
            return []

        with self.lock:

            self.load_model()

            embedding = self.model.encode(
                [text],
                normalize_embeddings=True
            )[0]

            unsafe_scores = (
                self.unsafe_embeddings @ embedding
            )

            safe_scores = (
                self.safe_embeddings @ embedding
            )

            best_safe = float(max(safe_scores))

            alerts = {}

            for index, score in enumerate(unsafe_scores):

                score = float(score)

                if score < self.threshold:
                    continue

                if score < best_safe + 0.05:
                    continue

                policy_id = self.policy_ids[index]

                if (
                    policy_id not in alerts
                    or score > alerts[policy_id]["similarity"]
                ):

                    alerts[policy_id] = {
                        "policy_id": policy_id,
                        "similarity": round(score, 4),
                        "source": "semantic_ai",
                        "status": "REVIEW",
                        "description": (
                            "Potential unsafe intent detected "
                            "through semantic similarity."
                        )
                    }

            return sorted(
                alerts.values(),
                key=lambda item: item["similarity"],
                reverse=True
            )
