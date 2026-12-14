# CSV Analyst MCP

A small [Model Context Protocol](https://modelcontextprotocol.io) server that lets an MCP client ask questions about a retail CSV. The server exposes six tools. Each one reads `data/OnlineRetail.csv` with pandas and returns columns, types, a numeric summary, missing-value counts, or the top products by quantity.

The client used in this project is Cursor. Cursor starts `server.py` over stdio and calls the tools on your behalf.

## What you can ask

Once the server is connected, prompts like these map directly onto the tools:

- Summarize the dataset
- Which columns are missing values?
- What are the column names and data types?
- What are the top products?

## Dataset

The file is `data/OnlineRetail.csv`, a transaction export with one row per invoice line. It is read with `latin-1` encoding because the product descriptions are not valid UTF-8.

| Column | Meaning |
| --- | --- |
| `InvoiceNo` | Invoice identifier. Cancellations in this dataset often start with `C`. |
| `StockCode` | Product code. |
| `Description` | Product name. This is the grouping key for top products. |
| `Quantity` | Units on the line. Values can be negative (returns and cancellations). |
| `InvoiceDate` | Timestamp of the invoice, for example `12/1/2010 8:26`. |
| `UnitPrice` | Price per unit. Can also be negative. |
| `CustomerID` | Customer identifier. This is the column with the most missing values. |
| `Country` | Country of the customer. |

The file has 541,909 rows. `summary` only describes the numeric columns (`Quantity`, `UnitPrice`, `CustomerID`). Text columns are omitted by `DataFrame.describe()`.

## Tools

All tools take no arguments. Every tool loads the CSV itself, so you do not need to call `load_data` before the others. The path is relative: the process working directory must be the project root, where the `data` folder lives.

| Tool | What it returns |
| --- | --- |
| `load_data` | The full dataframe. This response is very large; prefer the other tools for questions. |
| `summary` | `describe()` for the numeric columns: count, mean, std, min, quartiles, and max. |
| `get_columns` | Column names, in file order. |
| `get_data_types` | pandas dtypes, in the same order as `get_columns`. |
| `get_missing_values` | A map of column name to missing-value count. |
| `get_top_products` | The 10 `Description` values with the highest summed `Quantity`. |

`get_top_products` sums quantity, including negative lines, then sorts descending and keeps the first 10. It does not rank by revenue.

## Project layout

```
csv_analyst_mcp/
├── server.py              # MCP server and tool definitions
├── analyzer.py            # pandas functions the tools call
├── data/
│   └── OnlineRetail.csv   # dataset (not created by the server)
├── .cursor/
│   └── mcp.json           # Cursor MCP launch config for this project
├── pyproject.toml         # package metadata and dependencies
├── requirements.txt       # pip-style dependency list
├── .python-version        # 3.13
└── src/csv_analyst_mcp/   # package stub; the running server is server.py
```

`server.py` builds an `MCPServer` named `CSV analyzer`, registers each function with `@mcp.tool()`, and calls `mcp.run()`. With no transport argument, that uses stdio, which is what Cursor expects.

`analyzer.py` is plain pandas. The server does not keep a dataframe in memory between calls. Each tool reads the file again.

## Requirements

- Python 3.13 or newer
- [pandas](https://pandas.pydata.org/) 3.1.2 or newer
- [MCP Python SDK](https://github.com/modelcontextprotocol/python-sdk) 2.3.0 or newer, with the `cli` extra (`mcp[cli]`)

## Setup

From the project root.

With [uv](https://docs.astral.sh/uv/) (matches `pyproject.toml`):

```bash
uv sync
```

With pip and a virtual environment:

```bash
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

On macOS or Linux, activate with `source venv/bin/activate` instead.

`requirements.txt` pins the MCP package:

```text
pandas
MCP[cli]==2.3.0
```

`pyproject.toml` allows `mcp[cli]>=2.3.0` and `pandas>=3.1.2`.

## Run the server

Cursor launches the server for you. To start it yourself and confirm it boots, run this from the project root so `data/OnlineRetail.csv` resolves:

```bash
venv\Scripts\python.exe server.py
```

The process waits on stdin for MCP messages. It does not print a URL or open a port. Stop it with Ctrl+C.

Do not use the `csv-analyst-mcp` console script from `pyproject.toml` to start the analyst. That entry point only prints a hello message from `src/csv_analyst_mcp/__init__.py`. The analyst is `server.py`.

## Connect it in Cursor

This repo includes `.cursor/mcp.json`, which registers the server as `csv-analyst`:

```json
{
  "mcpServers": {
    "csv-analyst": {
      "command": "E:\\mcp_course\\csv_analyst_mcp\\venv\\Scripts\\python.exe",
      "args": [
        "E:\\mcp_course\\csv_analyst_mcp\\server.py"
      ],
      "env": {
        "PYTHONUNBUFFERED": "1"
      }
    }
  }
}
```

Update both paths if you clone the project somewhere else, or if your virtual environment is `.venv` instead of `venv`. `PYTHONUNBUFFERED` keeps Python from buffering stdio, which MCP needs for timely responses.

After saving the config, reload MCP servers in Cursor (Settings, then MCP). The server should list `load_data`, `summary`, `get_columns`, `get_missing_values`, `get_data_types`, and `get_top_products`.

If a tool fails with a file-not-found error, the working directory is not the project root. Cursor uses the workspace root when it starts a project server, which is the right directory for this config.

## Example results

These figures come from the included CSV.

**Missing values.** `CustomerID` is missing on 135,080 rows. `Description` is missing on 1,454 rows. The other six columns are complete.

**Top products by quantity**

| Product | Quantity |
| --- | ---: |
| WORLD WAR 2 GLIDERS ASSTD DESIGNS | 53,847 |
| JUMBO BAG RED RETROSPOT | 47,363 |
| ASSORTED COLOUR BIRD ORNAMENT | 36,381 |
| POPCORN HOLDER | 36,334 |
| PACK OF 72 RETROSPOT CAKE CASES | 36,039 |

## Notes and limits

- The CSV path is hardcoded as `data/OnlineRetail.csv` in `analyzer.load_data`. To point at another file, change that default.
- Tools reread the whole file on every call. That is simple and always current, and it is slow if you call several tools in a row on this 541,909-row file.
- `load_data` returns every row to the client. Use `summary`, `get_columns`, `get_data_types`, `get_missing_values`, or `get_top_products` unless you really need the raw table.
- `summary` ignores non-numeric columns. `get_data_types` is the way to see those.
- Quantity totals include returns. A product with many cancellations can rank lower than its gross sales.
- Product names are taken as stored, including trailing spaces (for example `MINI PAINT SET VINTAGE `).
