from langchain.agents import create_agent

from app.config import get_llm
from app.portfolio import read_portfolio
from langchain_tavily import TavilySearch
from langchain.agents.middleware import ToolCallLimitMiddleware
from langchain.tools import tool
from datetime import date

read_portfolio_agent = create_agent(
    model=get_llm(),
    tools=[read_portfolio],
    system_prompt=(
        "You read investment portfolios. Call read_portfolio with the path "
        "given by the user. Then summarize the holdings, sector weights and "
        "concentration risks in under 150 words. Use only numbers returned by "
        "the tool. If the tool returns an error, report it and stop."
    ),
    name="read_portfolio_agent",
)

_tavily = TavilySearch(max_results=3, topic="finance")


@tool
def tavily_tool(query: str) -> str:
    """Search the web for financial news and market information."""
    response = _tavily.invoke({"query": query})
    results = response.get("results", [])
    if not results:
        return f"No results: {response}"[:500]
    return "\n\n".join(
        f"{r.get('title')}\n{r.get('url')}\n{r.get('content', '')[:600]}"
        for r in results
    )


search_agent = create_agent(
    model=get_llm(),
    tools=[tavily_tool],
    middleware=[ToolCallLimitMiddleware(tool_name="tavily_tool", run_limit=2)],
    system_prompt=(
        f"Today is {date.today():%B %d, %Y}. Prefer the most recent news. "
        "You research market information using tavily_tool. Search at most "
        "twice. Answer in under 150 words and list the source URLs you used. "
        "Use only facts found in the search results, include their dates when "
        "available, and say so if something is missing."
    ),
    name="search_agent",
)