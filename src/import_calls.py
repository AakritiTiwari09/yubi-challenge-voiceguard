
import argparse
import json
import time

from src.database import AuditDatabase
from src.safety_engine import SafetyEngine
from src.models import Call, Message, Speaker


def main():

    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--input",
        default="data/sample_calls.jsonl"
    )

    args = parser.parse_args()

    engine = SafetyEngine()
    database = AuditDatabase()

    batch = []
    count = 0

    start = time.perf_counter()

    with open(
        args.input,
        "r",
        encoding="utf-8"
    ) as file:

        for line in file:

            if not line.strip():
                continue

            record = json.loads(line)

            call = Call(
                record["call_id"],
                [
                    Message(
                        Speaker(m["speaker"]),
                        m["text"]
                    )
                    for m in record["messages"]
                ]
            )

            batch.append(engine.audit(call))

            count += 1

            if len(batch) >= 1000:

                database.save_batch(batch)

                batch.clear()

                print(f"Processed {count:,} calls")

        if batch:
            database.save_batch(batch)

    elapsed = time.perf_counter() - start

    print("\nIMPORT COMPLETE")
    print(f"Calls processed: {count:,}")
    print(f"Execution time: {elapsed:.3f} seconds")
    print(f"Throughput: {count / elapsed:.2f} calls/sec")

    print(
        json.dumps(
            database.get_summary(),
            indent=4
        )
    )


if __name__ == "__main__":
    main()
