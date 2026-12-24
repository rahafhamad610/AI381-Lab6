"""Check tool routing on live or previously recorded golden-set answers."""
import argparse
import json
from pathlib import Path


def routing_rate(results):
    if not results:
        raise ValueError("No recorded answers")
    correct = 0
    for row in results:
        calls = row["tool_calls"]
        if row["type"] == "tool":
            ok = len(calls) == 1 and calls[0]["name"] == "predict_churn" and "churn_probability" in calls[0]["result"]
        else:
            ok = not calls
        correct += ok
        if not ok:
            print(f'{row["id"]}: unexpected or unsuccessful tool call')
    return correct / len(results)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("report", type=Path)
    parser.add_argument("--threshold", type=float, required=True)
    args = parser.parse_args()
    report = json.loads(args.report.read_text(encoding="utf-8"))
    rate = routing_rate(report["results"])
    print(f"Recorded tool routing: {rate:.2%}, threshold: {args.threshold:.2%}")
    if rate < args.threshold:
        raise SystemExit("FAILED: quality below the threshold")
