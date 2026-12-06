# Notebook

Manages an interactive Jupyter-style notebook session with a persistent kernel.

## What it does

A single `notebook` tool that wraps a persistent `EncreNotebookSession`. Unlike one-shot bash python, the session's kernel stays alive between cells, so variables defined in one cell remain available in later cells — making it suitable for iterative data exploration, long-running computation, and visualization. Actions:

- **create_cell** / **edit_cell** / **delete_cell** — manage cells (code or markdown).
- **execute_cell** — run one cell.
- **execute_all** — run the whole notebook.
- **get_output** — read a cell's output.
- **get_state** — inspect existing cells and kernel status.
- **reset** — restart the kernel.

## How to use

Call `get_state` to inspect existing cells and kernel status before issuing further actions. Avoid running very long computations with `execute_all` without a timeout — a single slow cell can block the whole run.

## Configuration

Optional dependency group `all`: `jupyter_client>=8`, `ipykernel>=6`.

## Requirements

Bundled with Encre Agent; `jupyter_client` and `ipykernel` must be installed to host the kernel.
