"""Run from the project root with the release files in a private directory."""

import argparse
import json
import sys
from pathlib import Path

from .inputs import audit
from .score import evaluate, summarize


def rounded(value):
    if isinstance(value, dict):
        return {key: rounded(x) for key, x in value.items()}
    if isinstance(value, list):
        return [rounded(x) for x in value]
    return round(value, 6) if isinstance(value, float) else value


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("data", type=Path, help="directory with files 03, 04, 05, 07")
    args = parser.parse_args()
    splits, report = audit(args.data)
    print("Admission passed", file=sys.stderr)
    for split, sessions in splits.items():
        days, totals = evaluate(args.data, sessions)
        print(f"{split}: {6 * len(sessions)} match recounts passed", file=sys.stderr)
        if split == "test":
            report["test"] = summarize(days, totals)
    print(json.dumps(rounded(report), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
