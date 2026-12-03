#!/usr/bin/env python3
"""Flag unusually high request counts in a local CSV file."""

import argparse
import csv
import statistics
from pathlib import Path


DEFAULT_CSV = Path(__file__).resolve().parents[1] / "data" / "synthetic_traffic.csv"


def parse_args():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "csv_file",
        nargs="?",
        type=Path,
        default=DEFAULT_CSV,
        help="CSV with timestamp and requests_per_second columns",
    )
    parser.add_argument(
        "--sigma",
        type=float,
        default=3.0,
        help="number of baseline standard deviations above the mean (default: 3)",
    )
    args = parser.parse_args()
    if args.sigma <= 0:
        parser.error("--sigma must be greater than zero")
    return args


def main():
    args = parse_args()
    try:
        with args.csv_file.open(newline="", encoding="utf-8") as handle:
            reader = csv.DictReader(handle)
            required = {"timestamp", "requests_per_second"}
            if reader.fieldnames is None or not required.issubset(reader.fieldnames):
                raise ValueError("CSV must include timestamp and requests_per_second columns")
            rows = list(reader)
    except OSError as error:
        raise SystemExit(f"Cannot read {args.csv_file}: {error}") from error
    except csv.Error as error:
        raise SystemExit(f"Could not parse CSV: {error}") from error

    if not rows:
        raise SystemExit("CSV has a header but no data rows")

    try:
        rates = [float(row["requests_per_second"]) for row in rows]
    except (TypeError, ValueError, KeyError) as error:
        raise SystemExit("Every row needs a numeric requests_per_second value") from error
    if any(rate < 0 for rate in rates):
        raise SystemExit("requests_per_second values cannot be negative")

    # Labels in the sample file are teaching metadata. Unlabeled files use all rows.
    if "label" in rows[0]:
        baseline = [
            float(row["requests_per_second"])
            for row in rows
            if row.get("label", "").strip().lower() == "normal"
        ]
    else:
        baseline = rates

    if len(baseline) < 2:
        raise SystemExit("Need at least two baseline rows (label them normal if using labels)")

    mean = statistics.mean(baseline)
    deviation = statistics.pstdev(baseline)
    threshold = mean + args.sigma * deviation

    print(f"File: {args.csv_file}")
    print(
        f"Baseline: {len(baseline)} rows | mean: {mean:.1f} requests/s "
        f"| alert threshold: {threshold:.1f} requests/s"
    )
    alerts = [
        row for row, rate in zip(rows, rates)
        if rate > threshold
    ]
    if not alerts:
        print("No rows exceeded the threshold.")
        return

    print(f"Rows above threshold: {len(alerts)}")
    for row in alerts:
        timestamp = row.get("timestamp", "unknown time")
        rate = float(row["requests_per_second"])
        print(f"  {timestamp}: {rate:.1f} requests/s")


if __name__ == "__main__":
    main()
