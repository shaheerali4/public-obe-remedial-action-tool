# OBE Remedial Action Tool

This public showcase illustrates how an Outcome-Based Education (OBE) tool tracks remedial reassessment for Course Learning Outcomes (CLOs). See [project links](project-links.md) for public availability.

## Sample student roster

Download [the synthetic CSV roster](examples/student-roster.csv) and open it in a spreadsheet editor. Each row represents one student and lists the CLOs they need to reassess. The first row of sample data lists two CLOs in a single cell. Keep that cell quoted when editing the CSV as plain text so its comma is preserved.

### Check your import

If your spreadsheet editor puts the whole row in one column, import the file as UTF-8 CSV with comma as the separator and double quote as the text qualifier. Treat the `Roll No` column as text when adapting the example to IDs with leading zeroes.

The imported sample should have six columns and two student rows for `DEMO-101 Sample Course`.

| Roll No | CLOs to reassess |
| --- | --- |
| `DEMO-001` | CLO1 and CLO2 |
| `DEMO-002` | CLO3 |

For `DEMO-001`, both CLOs belong in the sixth column. A seventh column means the quoted list was split during import.

The names, course, and IDs are fictional. Use synthetic records when sharing examples in this public repository, and keep real student records and generated reports in approved private storage.

The sample is an input illustration. Running the workflow requires access to the private application.
