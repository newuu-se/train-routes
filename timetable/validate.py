"""Checks forward.csv and return.csv next to this script, so a change in the site's layout
fails loudly instead of releasing a broken timetable.
"""

import csv
import re
import sys
from pathlib import Path

HERE = Path(__file__).parent
TERMINALS = ("ст. Южный вокзал", "ст. Ходжикент")


def read(name):
    with open(HERE / name, newline="", encoding="utf-8") as f:
        header, *rows = list(csv.reader(f))
    return header, rows


def check(name, first, last):
    header, rows = read(name)
    errors = []
    if header[0] != "station" or len(header) < 2:
        errors.append("header must be station followed by at least one train")
    errors += [f"train number {t!r} is not a number" for t in header[1:] if not t.isdigit()]
    if not rows or (rows[0][0], rows[-1][0]) != (first, last):
        errors.append(f"must run from {first} to {last}")
    for row in rows:
        if len(row) != len(header):
            errors.append(f"{row[0]}: {len(row) - 1} times for {len(header) - 1} trains")
    for i, train in enumerate(header[1:], start=1):
        times = [row[i] for row in rows if len(row) == len(header)]
        errors += [f"train {train}: bad time {t!r}" for t in times if not re.fullmatch(r"([01]\d|2[0-3]):[0-5]\d", t)]
        # HH:MM strings sort like times; every train here runs within one day.
        if times != sorted(set(times)):
            errors.append(f"train {train}: times do not increase stop by stop")
    return [f"{name}: {e}" for e in errors], [row[0] for row in rows]


def main():
    errors, forward = check("forward.csv", *TERMINALS)
    return_errors, back = check("return.csv", *reversed(TERMINALS))
    errors += return_errors
    # Same stops, but not strictly reversed: the site lists "о.п. Аранчи" before "ст. Аранчи"
    # in both directions, and the release keeps the source as it is.
    if sorted(forward) != sorted(back):
        errors.append("return.csv must stop at the same stations as forward.csv")
    if errors:
        sys.exit("\n".join(errors))
    print(f"OK: {len(forward)} stops, trains {read('forward.csv')[0][1:]} and {read('return.csv')[0][1:]}")


if __name__ == "__main__":
    main()
