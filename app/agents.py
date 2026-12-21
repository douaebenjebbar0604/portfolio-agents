from langchain.agents import create_agent

from app.config import get_llm
from app.portfolio import read_portfolio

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