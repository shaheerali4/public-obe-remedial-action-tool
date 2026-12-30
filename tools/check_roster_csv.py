"""Check the CSV format used by public OBE demo rosters."""

import argparse
import csv
import sys
from pathlib import Path


COLUMNS = (
    "S.No",
    "Course Name",
    "Serial",
    "Student Name",
    "Roll No",
    "CLOs to be re-evaluated",
)


def count_valid_rows(path: Path) -> int:
    """Return the number of data rows, or raise a format error."""
    with path.open(encoding="utf-8-sig", newline="") as file:
        reader = csv.reader(file, strict=True)
        try:
            first_line = file.readline()
            if "\x00" in first_line:
                raise ValueError("Line 1 contains NUL bytes. Export the roster as UTF-8 CSV.")
            for separator, name in ((";", "semicolon"), ("\t", "tab")):
                if tuple(next(csv.reader([first_line], delimiter=separator), ())) == COLUMNS:
                    raise ValueError(f"The header uses a {name} separator. Export the roster as comma-separated CSV.")
            file.seek(0)

            if tuple(next(reader, ())) != COLUMNS:
                raise ValueError("The first row must contain these columns in order: " + ", ".join(COLUMNS))

            count = 0
            for row in reader:
                if not row or (len(row) == len(COLUMNS) and not any(value.strip() for value in row)):
                    continue
                if len(row) != len(COLUMNS):
                    raise ValueError(
                        f"Line {reader.line_num}: expected {len(COLUMNS)} fields, got {len(row)}. "
                        "Put comma-separated CLOs inside double quotes."
                    )
                for column, value in zip(COLUMNS, row):
                    if "\x00" in value:
                        raise ValueError(f"Line {reader.line_num}: {column} contains a NUL byte.")
                    if not value.strip():
                        raise ValueError(f"Line {reader.line_num}: {column} is blank.")
                if any(not clo.strip() for clo in row[-1].split(",")):
                    raise ValueError(f"Line {reader.line_num}: the CLO list contains an empty item.")
                count += 1
            if not count:
                raise ValueError("Add at least one student row below the header.")
            return count
        except UnicodeDecodeError as error:
            raise ValueError("Save the roster as UTF-8 CSV and run the check again.") from error
        except csv.Error as error:
            raise ValueError(f"CSV format error near line {max(reader.line_num, 1)}: {error}") from error


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("roster", type=Path, help="Path to a UTF-8 demo roster CSV")
    args = parser.parse_args()

    try:
        count = count_valid_rows(args.roster)
    except (OSError, ValueError) as error:
        print(f"Roster check failed: {error}", file=sys.stderr)
        return 1
    print(f"Roster format OK ({count} data rows).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
