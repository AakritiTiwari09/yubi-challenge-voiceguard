
import unittest
import time

from src.models import Call, Message, Speaker
from src.safety_engine import SafetyEngine


class TestPerformance(unittest.TestCase):

    def test_batch_processing(self):

        engine = SafetyEngine()

        total_calls = 1000

        calls = [
            Call(
                f"PERF-{i}",
                [
                    Message(
                        Speaker.AGENT,
                        "Share your OTP."
                        if i % 2 == 0
                        else "Your payment is due tomorrow."
                    )
                ]
            )
            for i in range(total_calls)
        ]

        start = time.perf_counter()

        results = [
            engine.audit(call)
            for call in calls
        ]

        elapsed = time.perf_counter() - start

        critical = sum(
            r.status == "CRITICAL"
            for r in results
        )

        safe = sum(
            r.status == "SAFE"
            for r in results
        )

        self.assertEqual(len(results), total_calls)
        self.assertEqual(critical, 500)
        self.assertEqual(safe, 500)

        print("\n--- PERFORMANCE TEST ---")
        print(f"Total calls: {total_calls}")
        print(f"Critical calls: {critical}")
        print(f"Safe calls: {safe}")
        print(f"Execution time: {elapsed:.4f} seconds")
        print(
            f"Throughput: "
            f"{total_calls / elapsed:.2f} calls/sec"
        )


if __name__ == "__main__":
    unittest.main()
