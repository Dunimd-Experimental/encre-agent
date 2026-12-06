# Spreadsheet

Reads, writes, or inspects CSV and Excel (`.xlsx` / `.xls`) spreadsheet files.

## What it does

A `spreadsheet` tool with `read` / `write` / `list_sheets` actions. CSV is handled via the stdlib `csv` module; Excel via `openpyxl`. `read` extracts tabular data (capped at 100 rows with a trailing count), `write` dumps rows into a sheet (data as a JSON array of arrays for Excel; raw CSV text for CSV writes), and `list_sheets` lists worksheets in a workbook.

## How to use

Use it to extract tabular data, dump rows into a sheet, or list worksheets. It is not for Office documents (use the `document` tool) or PDFs (use the `pdf` tool), and it is not for heavy analytics better suited to pandas/SQL. Filter large sheets via `sheet_name` or pre-truncate the file, since the `range` parameter is parsed but not enforced on reads.

## Configuration

Optional dependency: `openpyxl>=3.1` (for `.xlsx` / `.xls`).

## Requirements

Bundled with Encre Agent; CSV works with the stdlib only.
