"""Keep a graduate application tracker in one simple CSV."""

import argparse
import csv
from datetime import date
from pathlib import Path
from tempfile import NamedTemporaryFile


COLUMNS = ("date_applied", "role", "stage")
STAGES = ("applied", "awaiting response", "action to be taken", "rejected")
DEFAULT_TRACKER = Path("applications.csv")


def application_date(value):
    # date.fromisoformat checks the calendar as well as the shape of the text.
    parsed = date.fromisoformat(value)
    if parsed.isoformat() != value:
        raise ValueError("Use YYYY-MM-DD for the date applied.")
    return parsed


def read_tracker(path):
    with path.open(encoding="utf-8-sig", newline="") as file:
        # DictReader maps the header names to the columns of each row.
        reader = csv.DictReader(file, strict=True)
        if tuple(reader.fieldnames or []) != COLUMNS:
            raise ValueError("Expected CSV header: date_applied,role,stage")

        applications = []
        seen = set()
        for row in reader:
            if None in row or any(value is None for value in row.values()):
                raise ValueError(f"Line {reader.line_num}: expected three fields.")
            row["role"] = row["role"].strip()
            try:
                if row["date_applied"]:
                    application_date(row["date_applied"])
            except ValueError as exc:
                raise ValueError(f"Line {reader.line_num}: invalid date applied.") from exc
            if not row["role"] or row["stage"] not in STAGES:
                raise ValueError(f"Line {reader.line_num}: missing role or invalid stage.")
            # A set lets us check for duplicate (date, role) pairs.
            key = (row["date_applied"], row["role"].casefold())
            if key in seen:
                raise ValueError(f"Line {reader.line_num}: duplicate application.")
            seen.add(key)
            applications.append(row)
    return applications


def write_tracker(path, applications):
    # Write beside the original, then replace it only after the write succeeds.
    # This avoids leaving a half-written tracker if writing fails.
    temporary = None
    try:
        with NamedTemporaryFile(
            mode="w", encoding="utf-8", newline="", dir=path.parent, delete=False
        ) as file:
            temporary = Path(file.name)
            writer = csv.DictWriter(file, fieldnames=COLUMNS, lineterminator="\n")
            writer.writeheader()
            writer.writerows(applications)
        temporary.replace(path)
    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)


def find_application(applications, date_applied, role):
    for row in applications:
        if row["date_applied"] == date_applied and row["role"].casefold() == role.casefold():
            return row
    return None


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--file", type=Path, default=DEFAULT_TRACKER)
    # Subparsers give each command its own arguments and --help text.
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("list", help="Show the tracker")
    for name in ("add", "set-stage"):
        command = commands.add_parser(name)
        command.add_argument("date_applied", help="YYYY-MM-DD")
        command.add_argument("role", help="Use quotes around roles with spaces")
        command.add_argument("stage", choices=STAGES)

    args = parser.parse_args()
    try:
        if args.command == "add" and not args.file.exists():
            applications = []
        else:
            applications = read_tracker(args.file)

        if args.command == "list":
            if not applications:
                print("No applications recorded.")
            # ISO dates sort correctly as text because year comes first.
            for row in sorted(applications, key=lambda item: item["date_applied"], reverse=True):
                print(f'{row["date_applied"] or "Date unverified"} | {row["role"]} | {row["stage"]}')
            return

        # An imported record can have an unknown date; don't invent one.
        if args.date_applied or args.command == "add":
            application_date(args.date_applied)
        role = args.role.strip()
        if not role:
            raise ValueError("Enter a role.")
        existing = find_application(applications, args.date_applied, role)

        if args.command == "add":
            if existing is not None:
                raise ValueError("Application already exists. Use set-stage to update it.")
            applications.append({"date_applied": args.date_applied, "role": role, "stage": args.stage})
        else:
            if existing is None:
                raise ValueError("No application matches that date and role.")
            if existing["stage"] == args.stage:
                print("Stage unchanged.")
                return
            existing["stage"] = args.stage

        write_tracker(args.file, applications)
        print(f"Saved: {role} | {args.stage}")
    except (OSError, ValueError, csv.Error) as exc:
        parser.exit(1, f"GradTrack: {exc}\n")


if __name__ == "__main__":
    main()
