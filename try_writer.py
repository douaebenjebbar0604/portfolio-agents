import json

from app.agents import doc_writer_agent
from app.portfolio import load_portfolio

portfolio = json.dumps(load_portfolio("data/portfolio.json"))
research = (
    "AAPL: December-quarter gross margin guidance of 45-46%, pressured by memory costs. "
    "Source: https://finance.yahoo.com/markets/stocks/articles/apple-above-5-trillion-first-131336874.html"
)

prompt = f"Portfolio:\n{portfolio}\n\nMarket research:\n{research}"
result = doc_writer_agent.invoke({"messages": [{"role": "user", "content": prompt}]})
print(result["messages"][-1].content)