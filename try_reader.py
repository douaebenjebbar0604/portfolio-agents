from app.agents import read_portfolio_agent

result = read_portfolio_agent.invoke(
    {"messages": [{"role": "user", "content": "Analyze data/portfolio.json"}]}
)

for message in result["messages"]:
    message.pretty_print()