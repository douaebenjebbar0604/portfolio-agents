# Portfolio Agents
Multi-agent investment portfolio assistant built with LangGraph. It analyzes a
portfolio, researches the market and writes a structured report, through either
a command line interface or a Streamlit web UI.

## Architecture
```mermaid
graph TD
    U[User request] --> S[team_supervisor]
    S --> R[read_portfolio_agent]
    S --> W[search_agent]
    S --> D[doc_writer_agent]
    R --> S
    W --> S
    D --> S
    S --> E[End]
```

| Agent | Role | Tool |
|---|---|---|
| team_supervisor | Routes each step | none |
| read_portfolio_agent | Reads and summarizes the portfolio | read_portfolio |
| search_agent | Finds market information | tavily_tool |
| doc_writer_agent | Writes the report | none |

## Communication and decisions
- Agents communicate through a shared graph state, coordinated by the supervisor.
- The supervisor uses an LLM with structured output to choose the next agent.
- Code guardrails: a report needs portfolio data and research, no agent runs
  twice, and a read error stops the run.
- Gains and losses are calculated in Python, not by the LLM.
- Research runs once per holding, with short excerpts to respect token limits.

## Benefits
Each agent has a focused prompt and only the tools it needs, can be tested
separately, and can be replaced without rewriting the others.

## Project structure
```
app/            agents, graph, tools and CLI
ui/             Streamlit web interface
data/           sample portfolio
tests/          unit tests
reports/        generated reports
```

## Setup
Requires Python 3.10+.
1. `pip install -r requirements.txt`
2. Copy `.env.example` to `.env` and add your Groq and Tavily API keys.

## Usage
Run all commands from the project root, inside the virtual environment.

**Command line**

    python -m app.main "Write a report on my portfolio"
    python -m app.main "What is my sector allocation?" --portfolio data/portfolio.json

Reports are saved in `reports/`.

**Web interface**

    python -m streamlit run ui/streamlit_app.py

The UI lets you type a request, upload a portfolio JSON, watch the agents work,
see which agents ran, and download the report as Markdown.

## Portfolio format
A JSON list of holdings, each with: `symbol`, `sector`, `quantity`,
`purchase_price`, `total_invested`, `purchase_date`.

## Tests

    python -m pytest

## Limitations
- Allocation is based on invested amount, not market value.
- Current prices come from Yahoo Finance through `yfinance` (unofficial) and may
  be missing or delayed.
- Sample data is illustrative. This is not financial advice.
- The free Groq tier has low token limits, so runs can be slow.