
import argparse
import json
import math
import platform
import time

from collections import Counter
from pathlib import Path

from src.models import Call, Message, Speaker
from src.safety_engine import SafetyEngine


def percentile(values, p):

    if not values:
        return 0.0

    ordered = sorted(values)

    index = max(
        0,
        math.ceil(p / 100 * len(ordered)) - 1
    )

    return ordered[index]


def divide(a, b):
    return a / b if b else 0.0


def run_benchmark(dataset_path):

    engine = SafetyEngine()

    latencies = []
    statuses = Counter()
    scenarios = Counter()
    missed_policies = Counter()

    policy_tp = 0
    policy_fp = 0
    policy_fn = 0

    tp = fp = tn = fn = 0
    exact_matches = 0
    total_calls = 0

    start = time.perf_counter()

    with open(
        dataset_path,
        "r",
        encoding="utf-8"
    ) as file:

        for line in file:

            if not line.strip():
                continue

            record = json.loads(line)

            call = Call(
                call_id=record["call_id"],
                messages=[
                    Message(
                        Speaker(message["speaker"]),
                        message["text"]
                    )
                    for message in record["messages"]
                ]
            )

            expected = set(
                record["expected_policies"]
            )

            call_start = time.perf_counter_ns()

            result = engine.audit(call)

            elapsed_ms = (
                time.perf_counter_ns() - call_start
            ) / 1_000_000

            latencies.append(elapsed_ms)

            detected = {
                v.policy_id
                for v in result.violations
            }

            actual_positive = bool(expected)
            predicted_positive = bool(detected)

            if actual_positive and predicted_positive:
                tp += 1

            elif not actual_positive and predicted_positive:
                fp += 1

            elif actual_positive and not predicted_positive:
                fn += 1

            else:
                tn += 1

            policy_tp += len(expected & detected)
            policy_fp += len(detected - expected)
            policy_fn += len(expected - detected)

            if expected == detected:
                exact_matches += 1

            for policy in expected - detected:
                missed_policies[policy] += 1

            statuses[result.status] += 1

            scenarios[
                record.get("scenario", "unknown")
            ] += 1

            total_calls += 1

    total_time = time.perf_counter() - start

    if total_calls == 0:
        raise ValueError("Dataset is empty")

    precision = divide(tp, tp + fp)
    recall = divide(tp, tp + fn)

    f1 = divide(
        2 * precision * recall,
        precision + recall
    )

    policy_precision = divide(
        policy_tp,
        policy_tp + policy_fp
    )

    policy_recall = divide(
        policy_tp,
        policy_tp + policy_fn
    )

    policy_f1 = divide(
        2 * policy_precision * policy_recall,
        policy_precision + policy_recall
    )

    report = {
        "environment": {
            "python_version": platform.python_version(),
            "operating_system": platform.platform(),
            "processor": platform.processor()
        },

        "dataset": str(dataset_path),

        "total_calls": total_calls,

        "execution_time_seconds": round(
            total_time, 4
        ),

        "throughput_calls_per_second": round(
            total_calls / total_time, 2
        ),

        "latency_ms": {
            "mean": round(
                sum(latencies) / len(latencies), 6
            ),
            "p50": round(percentile(latencies, 50), 6),
            "p95": round(percentile(latencies, 95), 6),
            "p99": round(percentile(latencies, 99), 6),
            "max": round(max(latencies), 6)
        },

        "classification_metrics": {
            "accuracy": round(
                divide(tp + tn, total_calls), 6
            ),
            "precision": round(precision, 6),
            "recall": round(recall, 6),
            "f1_score": round(f1, 6)
        },

        "policy_metrics": {
            "precision": round(policy_precision, 6),
            "recall": round(policy_recall, 6),
            "f1_score": round(policy_f1, 6),
            "exact_match_accuracy": round(
                exact_matches / total_calls, 6
            )
        },

        "confusion_matrix": {
            "true_positive": tp,
            "true_negative": tn,
            "false_positive": fp,
            "false_negative": fn
        },

        "status_distribution": dict(statuses),

        "scenario_distribution": dict(scenarios),

        "missed_policies": dict(missed_policies)
    }

    return report


def main():

    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--input",
        default="data/generated_calls.jsonl"
    )

    parser.add_argument(
        "--output",
        default="reports/benchmark_results.json"
    )

    args = parser.parse_args()

    report = run_benchmark(args.input)

    output_path = Path(args.output)

    output_path.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    with output_path.open(
        "w", encoding="utf-8"
    ) as file:

        json.dump(report, file, indent=4)

    print("=" * 60)
    print("VOICEGUARD AI - PERFORMANCE BENCHMARK")
    print("=" * 60)

    print(json.dumps(report, indent=4))

    print("=" * 60)
    print(f"Report saved to: {output_path}")


if __name__ == "__main__":
    main()
