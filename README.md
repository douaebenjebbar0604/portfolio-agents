# Portfolio Agents
Multi-agent investment portfolio assistant built with LangGraph.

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
- Code guardrails: a report needs portfolio data and research, no agent runs twice, and a read error stops the run.

## Benefits
Each agent has a focused prompt and only the tools it needs, can be tested
separately, and can be replaced without rewriting the others.

## Setup
Requires Python 3.10+.
1. `pip install -r requirements.txt`
2. Copy `.env.example` to `.env` and add your API keys.

## Usage
    python -m app.main "Write a report on my portfolio"
    python -m app.main "What is my sector allocation?" --portfolio data/portfolio.json

## Tests
    python -m pytest

## Limitations
- Allocation is based on invested amount, not market value.
- Current prices come from web search and may be missing or outdated.
- Sample data is illustrative. This is not financial advice.