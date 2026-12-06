# Database

Executes SQL queries, DDL/DML, and NoSQL operations against connected relational, document, or key-value databases.

## What it does

A single `database` tool supporting SQLite, PostgreSQL, MySQL, SQL Server, Oracle, DuckDB, ClickHouse, MongoDB, and Redis. It provides full CRUD, schema introspection, indexing, query plan, size stats, export, and database-specific metadata through a broad action set: `query`, `execute`, `tables`, `views`, `indexes`, `describe`, `explain`, `size`, `export`, `metadata`, `ping`, `close_pool`, `close_all`, `list_databases`, `create_database`, plus `mongodb` and `redis` actions for the NoSQL engines.

- **Relational** — SQLite, PostgreSQL, MySQL, SQL Server, Oracle, DuckDB, ClickHouse.
- **Document** — MongoDB (via the `mongodb` action).
- **Key-value** — Redis (via the `redis` action).

## How to use

Call `database` with an action, the connection, and the SQL or operation parameters. `query` returns rows; `execute` runs DDL/DML; `explain` shows the query plan; `export` writes results to a file.

## Configuration

Connection strings/credentials come from the gateway config or per-call connection params. Optional dependencies (per engine): `aiosqlite`, `asyncpg`, `aiomysql`, `pymssql`, `oracledb`, `duckdb`, `clickhouse-driver`, `motor`/`pymongo`, `redis`.

## Requirements

Bundled with Encre Agent; the driver for the target engine is installed on demand.
