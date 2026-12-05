
import subprocess
import sys
import time
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def run_step(title, arguments):

    print("\n" + "=" * 60, flush=True)
    print(title, flush=True)
    print("=" * 60, flush=True)

    subprocess.run(
        [sys.executable, *arguments],
        cwd=ROOT,
        check=True
    )


def main():

    start = time.perf_counter()

    print("VOICEGUARD AI - END-TO-END EXECUTION")

    run_step(
        "STEP 1: Automated verification",
        [
            "-m", "unittest", "discover",
            "-s", "tests", "-v"
        ]
    )

    run_step(
        "STEP 2: Generate evaluation dataset",
        [
            "-m", "src.data_generator",
            "--count", "1000",
            "--seed", "2026",
            "--output", "data/sample_calls.jsonl"
        ]
    )

    run_step(
        "STEP 3: Benchmark safety engine",
        [
            "-m", "src.benchmark",
            "--input", "data/sample_calls.jsonl",
            "--output", "reports/sample_benchmark.json"
        ]
    )

    run_step(
        "STEP 4: Store audit results",
        [
            "-m", "src.import_calls",
            "--input", "data/sample_calls.jsonl"
        ]
    )

    elapsed = time.perf_counter() - start

    print("\n" + "=" * 60)
    print("EXECUTION COMPLETED SUCCESSFULLY")
    print(f"Total execution time: {elapsed:.3f} seconds")

    if elapsed <= 180:
        print("Three-minute execution target: MET")
    else:
        print("Three-minute execution target: NOT MET")

    print("Benchmark: reports/sample_benchmark.json")
    print("Database: reports/voiceguard.db")
    print("Dashboard command: python -m src.server")
    print("=" * 60)


if __name__ == "__main__":
    main()
