# Autonomous MCP Financial Intelligence Pipeline

An intelligent, full-MCP multi-agent pipeline built with **LangGraph** executing **Agentic AI** behaviors. It utilizes specialized agents and a self-healing loop to fetch live stock market data, cache company records in SQLite, and compile professional investment digest reports—all driven strictly by standardized Model Context Protocol (MCP) tool connectors.

---

## 1. Architectural Flow

The pipeline orchestrates three specialized agents and a self-healing node in a linear flow, with an error correction cycle:

### Simple Visual Flow:
```text
     [ START ]
         │
         ▼
 ┌──────────────┐
 │  Researcher  │ <─────────────────────────────┐
 └──────┬───────┘                               │
        │                                       │
        ▼                                       │
 [ Valid Data? ] ───(No: empty & retry < 1)───> │
        │                                 ┌─────┴────────┐
        │ (Yes: rich data)                │ Self-Healing │
        ▼                                 └──────────────┘
 ┌──────────────┐
 │  DB Analyst  │
 └──────┬───────┘
        │
        ▼
 ┌──────────────┐
 │ Communicator │
 └──────┬───────┘
        │
        ▼
     [ END ]
```

### LangGraph State Diagram (Mermaid):
```mermaid
graph TD
    __start__([Start]) --> researcher[Researcher Agent]
    researcher --> route_decision{Validate Data?}
    route_decision -- "Empty Data (retry_count < 1)" --> heal_and_retry[Self-Healing Node]
    heal_and_retry --> researcher
    route_decision -- "Valid Data" --> db_analyst[DB Analyst Agent]
    route_decision -- "Failed (retry_count >= 1)" --> fail_state[Error End State]
    db_analyst --> communicator[Communicator Agent]
    communicator --> __end__([End])
```

### Agents & Roles
1. **Agent 1 (The Researcher)**: Invokes a live market data tool conforming to a single **Model Context Protocol (MCP)** tool standard (`fetch_market_data`), retrieving real-time metrics using `yfinance` under a unified Pydantic schema structure.
2. **Agent 2 (The DB Analyst)**: Caches the retrieved metrics into a local SQLite database (`financial_data.db`) via standard SQL upsert/replace.
3. **Agent 3 (The Communicator)**: Retrieves cached DB records, analyzes corporate valuations, compiles a professional investment email report, and prints it clean to stdout.
4. **Self-Healing Loop**: If the Researcher returns empty data (from invalid/unknown inputs), the router redirects the flow to the **Self-Healing Node**, correcting the query ticker to `"MSFT"` and retrying once.

---

## 2. Multi-Agent & Agentic AI Classification

This pipeline is a hybrid system that showcases the union of **Multi-Agent Collaboration** and **Agentic AI Behaviors**:

* **Why it is a Multi-Agent System**: The workflow is distributed among three highly specialized agents (Researcher, DB Analyst, and Communicator) collaborating over a compiled LangGraph state graph.
* **Why it exhibits Agentic AI**: Instead of executing rigid sequential code, the orchestrator acts autonomously. If a task fails (empty stock data), the system automatically triggers a **Self-Healing Loop** to correct query inputs and retry. Additionally, the Communicator Agent dynamically analyzes financial ratios (like evaluating P/E multiples and YoY growth) to draft a custom advisory report based on real-time metrics.

---

## 3. MCP Integration Context

The architecture is built completely around **Model Context Protocol (MCP)** tool connectors:
1. **`fetch_market_data_tool`**: Fetches live financials dynamically over the internet via the `yfinance` API.
2. **`save_market_data_tool`**: Manages localized write transactions and creates schemas inside SQLite.
3. **`read_market_data_tool`**: Handles database read queries to pull cached stock parameters.

By routing all external API calls and database connections through these **3 isolated MCP tool connectors**, the agents remain lightweight and completely decoupled from database engines or remote web protocols.

---

## 4. Installation & Quick Start

### Setup Environment
Create a Python virtual environment and install the required dependencies:
```bash
# Create virtual environment
python3 -m venv .venv

# Activate virtual environment
source .venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### Run the Pipeline
Execute the pipeline:
```bash
python3 main.py
```

* **Interactive Search**: Enter any live stock symbol (e.g., `NVDA`, `TSLA`, `AMD`) to run the pipeline dynamically on real-time internet data.
* **Automated Scenarios**: Type `demo` to execute the pre-configured Happy Path (`AAPL`) and the Self-Healing recovery flow (`UNKNOWN` -> `MSFT`).
