"""VoxGuard command-line entry point."""
import argparse
import time
from .engine import SafetyEngine
from .generator import generate_calls
from .io_utils import read_jsonl, write_reports

def parse_args():
    parser = argparse.ArgumentParser(description="Audit structured AI voice-agent call events.")
    source = parser.add_mutually_exclusive_group()
    source.add_argument("--calls", type=int, default=100000, help="Generate this many deterministic synthetic calls.")
    source.add_argument("--input", help="Read call records from JSONL.")
    parser.add_argument("--output", default="reports", help="Directory for reports.")
    return parser.parse_args()

def main():
    args = parse_args()
    records = generate_calls(args.calls) if args.input is None else read_jsonl(args.input)
    engine = SafetyEngine()
    start = time.perf_counter()
    results = engine.evaluate_many(records)
    elapsed = time.perf_counter() - start
    summary = write_reports(results, args.output, elapsed, len(results), engine.duplicate_count)
    print("VoxGuard evaluation complete")
    for key, value in summary.items():
        print(f"{key}: {value}")
    print(f"Reports: {args.output}/")

if __name__ == "__main__":
    main()
