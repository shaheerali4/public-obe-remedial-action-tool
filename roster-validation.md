# Check a demo roster before sharing it

Run the checker with Python 3 from the repository root. Supply the path to your synthetic roster.

```sh
python tools/check_roster_csv.py path/to/demo-roster.csv
```

The checker reads UTF-8 CSV, including files with a BOM, and reports the first format problem it finds. Student rows should have six nonempty fields. The checker skips empty lines and rows with six blank cells. When a student needs to reassess multiple CLOs, put the comma-separated list in a single quoted cell. For example, use `"CLO1, CLO2"` and check for extra commas or blank items.

If your spreadsheet app saved the roster in another encoding, export it again as CSV UTF-8 before running the checker. Choose comma as the separator when the spreadsheet app defaults to semicolon or tab.

Use fictional records. The checker only verifies the CSV layout and cannot identify real student data or validate application-specific rules.
