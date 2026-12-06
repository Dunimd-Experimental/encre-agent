# XLSX

Reads, writes, and inspects Excel (`.xlsx`/`.xls`) and CSV files — values only, no formulas or styling.

## What it does

A spreadsheet tool built on `openpyxl` (Excel) and the stdlib `csv` module. It reads and writes cell values without touching formulas or formatting.

- **`list_sheets`** — enumerate the sheets in a workbook.
- **`read`** — return the header row plus up to 100 rows and the total row count for a given sheet.
- **`write`** — write a sheet from CSV text or a JSON array of arrays, then re-read to verify.

## How to use

Trigger it on "read this spreadsheet", "write this data to Excel", or "list sheets". Workflow: `list_sheets` first (never assume `Sheet1`), read the right `sheet_name`, compare the total vs 100 — if larger, switch to the notebook tool. After writing, re-read to verify.

## Configuration

None required beyond `openpyxl>=3.1` for `.xlsx` (CSV uses stdlib).

## Requirements

Bundled with Encre Agent; `openpyxl` installed on demand for Excel files.
