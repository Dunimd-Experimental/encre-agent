# Data Analysis

Runs in-process analytical queries on local data using DuckDB via `scripts/analyze.py`.

## What it does

DuckDB is embedded in-process, so no database server is needed. The skill's `analyze.py` script gives a fast path to:

- **Schema inspection** — see the tables and columns of a dataset.
- **SQL queries** — run arbitrary aggregation and filtering SQL.
- **Aggregates** — group-by, counts, sums, averages.
- **Cross-file joins** — join data across multiple CSV/JSON files.
- **Export** — write results to CSV, JSON, or Markdown.

It auto-installs `duckdb` and `openpyxl` on first use.

## How to use

Trigger when the user wants to explore, aggregate, or join data files. Run `python scripts/analyze.py` with the file path and query, or inspect the schema first to design the query.

## Configuration

None required; `duckdb` and `openpyxl` are installed automatically.

## Requirements

Bundled with Encre Agent; Python with `duckdb` available.
