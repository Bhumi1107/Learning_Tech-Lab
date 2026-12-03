"""ShiftWatch: compare one numeric feature across two datasets.

Python 3.9+, standard library only.
Run: python shiftwatch.py --demo
Or:  python shiftwatch.py baseline.csv current.csv --column score
The empirical KS distance measures distribution change (0 to 1).
It is descriptive, not a significance test or a production drift alert.
"""
import argparse
import csv
import math
from bisect import bisect_right
from statistics import mean


def load_column(filename, column):
    values = []
    missing = 0
    with open(filename, encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file)
        if not reader.fieldnames or reader.fieldnames.count(column) != 1:
            raise ValueError(f"Expected exactly one column named {column!r}")
        for row in reader:
            if None in row or any(value is None for value in row.values()):
                raise ValueError(f"Malformed CSV row {reader.line_num}")
            raw = row[column].strip()
            if not raw:
                missing += 1
                continue
            try:
                number = float(raw)
                if not math.isfinite(number):
                    raise ValueError
            except ValueError:
                raise ValueError(f"Non-finite or nonnumeric value on row {reader.line_num}") from None
            values.append(number)
    return values, missing


def ks_distance(baseline, current):
    if not baseline or not current:
        raise ValueError("Both datasets need at least one numeric value")
    a, b = sorted(baseline), sorted(current)
    return max(abs(bisect_right(a, x) / len(a) - bisect_right(b, x) / len(b))
               for x in set(a + b))


def compare(baseline, current, baseline_missing=0, current_missing=0):
    distance = ks_distance(baseline, current)
    return {
        "baseline_count": len(baseline),
        "current_count": len(current),
        "baseline_mean": mean(baseline),
        "current_mean": mean(current),
        "baseline_missing_rate": baseline_missing / (len(baseline) + baseline_missing),
        "current_missing_rate": current_missing / (len(current) + current_missing),
        "ks_distance": distance,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("baseline", nargs="?")
    parser.add_argument("current", nargs="?")
    parser.add_argument("--column", default="score")
    parser.add_argument("--demo", action="store_true")
    args = parser.parse_args()
    try:
        if args.demo:
            if args.baseline or args.current:
                parser.error("Use --demo or two CSV paths, not both")
            baseline, current = [10, 20, 30, 40, 50], [30, 40, 50, 60, 70]
            bm, cm = 0, 1  # Fictional sample: one missing current value.
        elif args.baseline and args.current:
            baseline, bm = load_column(args.baseline, args.column)
            current, cm = load_column(args.current, args.column)
        else:
            parser.error("Provide two CSV paths or --demo")
        report = compare(baseline, current, bm, cm)
    except (OSError, ValueError, csv.Error) as error:
        parser.error(str(error))
    print("ShiftWatch | numeric feature comparison")
    for key, value in report.items():
        print(f"{key}: {value:.4f}" if isinstance(value, float) else f"{key}: {value}")
    print("Descriptive only: no automatic drift verdict.")


if __name__ == "__main__":
    main()
