from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from tools.check_roster_csv import count_valid_rows


HEADER = "S.No,Course Name,Serial,Student Name,Roll No,CLOs to be re-evaluated\n"
RECORD = '1,DEMO-101,1,Example Student,DEMO-001,"CLO1, CLO2"\n'


class RosterFormatTests(unittest.TestCase):
    def setUp(self):
        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.path = Path(directory.name) / "roster.csv"

    def check(self, contents):
        self.path.write_text(contents, encoding="utf-8")
        return count_valid_rows(self.path)

    def test_bom_and_quoted_clo_list_are_accepted(self):
        self.assertEqual(self.check("\ufeff" + HEADER + "\n" + RECORD), 1)

    def test_header_only_has_no_student_rows(self):
        with self.assertRaisesRegex(ValueError, "Add at least one student row"):
            self.check(HEADER)

    def test_unquoted_clo_list_reports_row_number(self):
        with self.assertRaisesRegex(ValueError, r"Line 2: expected 6 fields, got 7"):
            self.check(HEADER + RECORD.replace('"CLO1, CLO2"', "CLO1, CLO2"))

    def test_blank_roll_number_reports_column(self):
        with self.assertRaisesRegex(ValueError, r"Line 2: Roll No is blank"):
            self.check(HEADER + RECORD.replace("DEMO-001", ""))

    def test_reordered_columns_are_rejected(self):
        with self.assertRaisesRegex(ValueError, "first row must contain these columns in order"):
            self.check(HEADER.replace("S.No,Course Name", "Course Name,S.No") + RECORD)

    def test_malformed_csv_reports_line(self):
        invalid = RECORD.replace('"CLO1, CLO2"', '"CLO1, CLO2')
        with self.assertRaisesRegex(ValueError, "CSV format error near line 2"):
            self.check(HEADER + invalid)

    def test_clo_list_rejects_empty_items(self):
        for clo_list in ("CLO1,", ",CLO2", "CLO1, ,CLO3"):
            with self.subTest(clo_list=clo_list):
                with self.assertRaisesRegex(ValueError, "Line 2: the CLO list contains an empty item"):
                    self.check(HEADER + RECORD.replace("CLO1, CLO2", clo_list))

    def test_non_utf8_roster_explains_how_to_export_it(self):
        contents = HEADER + RECORD.replace("Example Student", "Stéphanie Demo")
        self.assertEqual(self.check(contents), 1)
        self.path.write_text(contents, encoding="utf-16")
        with self.assertRaisesRegex(ValueError, "Save the roster as UTF-8 CSV"):
            count_valid_rows(self.path)

    def test_spreadsheet_delimiters_get_specific_export_guidance(self):
        columns = HEADER.strip().split(",")
        for separator, name in ((";", "semicolon"), ("\t", "tab")):
            with self.subTest(separator=name):
                quoted_header = separator.join(f'"{column}"' for column in columns) + "\n"
                with self.assertRaisesRegex(ValueError, f"uses a {name} separator"):
                    self.check(quoted_header)

    def test_utf16_header_without_bom_recommends_utf8(self):
        self.path.write_bytes((HEADER + RECORD).encode("utf-16-le"))
        with self.assertRaisesRegex(ValueError, "Line 1 contains NUL bytes"):
            count_valid_rows(self.path)

    def test_nul_byte_in_a_data_field_identifies_the_row_and_column(self):
        with self.assertRaisesRegex(ValueError, "Line 2: Student Name contains a NUL byte"):
            self.check(HEADER + RECORD.replace("Example Student", "Example\x00 Student"))

    def test_ignores_six_empty_cells_left_by_a_spreadsheet(self):
        blank_row = ',," ",,,\n'
        self.assertEqual(self.check(HEADER + blank_row + RECORD + blank_row), 1)
        with self.assertRaisesRegex(ValueError, "Add at least one student row"):
            self.check(HEADER + blank_row)
