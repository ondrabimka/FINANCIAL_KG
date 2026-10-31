# Financial Knowledge Graph

## Overview
This project aims to create a comprehensive Financial Knowledge Graph. Currently, the Knowledge Graph contains information about companies, their stock prices, and financial metrics from Yahoo Finance, using the yfinance library. The data is translated into a graph database schema and stored in Memgraph.
The Knowledge Graph provides a structured representation of financial data, allowing for efficient querying and analysis.

Once the Docker container is running, the Knowledge Graph can be queried using the Memgraph Lab interface or via the built-in MCP server by any AI agent (GitHub Copilot, Claude Desktop, etc.).

The database will be fetched once the container is running and will be updated every working day after the market closes.
To modify the list of companies, edit the `.env` file in the root directory and to modify the update frequency, edit the [Dockerfile](src/Dockerfile) cron job.

The data is being stored in data/ directory in the root directory of the project. The data is stored in CSV format and can be used for further analysis or visualization. Only the most recent data is stored in the memgraph database.

## Features
- Fetches financial data from Yahoo Finance using the yfinance library.
- Translates the fetched data into a graph database schema.
- Stores the data in Memgraph, a high-performance graph database.
- Provides query capabilities to explore and analyze the financial data.
- Exposes a [Model Context Protocol (MCP)](https://memgraph.com/docs/ai-ecosystem/mcp) server so AI agents can query the graph using natural language.
- Can be easily deployed using Docker.

## Prerequisites
- Docker
- Docker Compose

## Installation
1. Clone the repository: `git clone https://github.com/ondrabimka/FINANCIAL_KG`
2. Change into the project directory: `cd FINANCIAL_KG`
3. Create a `.env` file in the root directory with the following content (or copy the `.env.example` file and rename it to `.env`):
```
TICKERS=GOOGL,AAPL,MSFT

QUICK_CONNECT_MG_HOST=memgraph # docker deployment
QUICK_CONNECT_MG_PORT=7687     # docker deployment
```
If `TICKERS` is not set, ingestion falls back to a CSV source (default: `data/nasdaq_screener_1721725526813.csv`, configurable via `TICKERS_CSV`).
4. Run docker-compose: `docker-compose up -d`

## Usage
Data is fetched automatically from Yahoo Finance and translated into a graph database schema. The Knowledge Graph can be queried using the Memgraph Lab interface.
1. Lab is available at `http://localhost:3000`

![Screenshot](img/screenshot_memgraph.png)

## MCP Server
The stack includes a [Memgraph MCP server](https://memgraph.com/docs/ai-ecosystem/mcp) that exposes the graph database to AI agents via the Model Context Protocol.

| Endpoint | URL |
|---|---|
| HTTP (Streamable) | `http://localhost:8000/mcp/` |

The MCP service is defined in [mcp/Dockerfile](mcp/Dockerfile) and starts automatically with `docker-compose up`.

### GitHub Copilot (VS Code)
The repository includes [.vscode/mcp.json](.vscode/mcp.json) which registers the MCP server with VS Code automatically. Open GitHub Copilot in **Agent mode** and you can query the graph in natural language, e.g.:
- *"Which ticker has the highest P/E ratio?"*
- *"Show me all institutions holding more than 5% of AAPL."*
- *"What insider transactions happened for MSFT in the last quarter?"*

Repository-level Copilot coding guidance is stored in [.github/copilot-instructions.md](.github/copilot-instructions.md).

Specialized Copilot prompt agents are available in [.github/prompts](.github/prompts):
- `ingestion-operations-agent.prompt.md`
- `graph-schema-agent.prompt.md`
- `cypher-analysis-agent.prompt.md`
- `data-quality-agent.prompt.md`
- `tests-agent.prompt.md`

### Claude Desktop
Add the following to `$env:AppData\Claude\claude_desktop_config.json` (Windows) or `~/Library/Application Support/Claude/claude_desktop_config.json` (macOS):
```json
{
  "mcpServers": {
    "mcp-memgraph": {
      "command": "docker",
      "args": [
        "run", "--rm", "-i",
        "-e", "MCP_TRANSPORT=stdio",
        "-e", "MEMGRAPH_URL=bolt://host.docker.internal:7687",
        "memgraph-mcp"
      ]
    }
  }
}
```

## Database schema
Database schema is defined in [Models](src/db/models.py)

![Financial_KG](img/Financial_KG.png)

## TODO
- Explore Yfinance data in more detail

## Contributing
Contributions are welcome! Please follow the code style and structure of the project (to some extent).
