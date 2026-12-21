from app.agents import search_agent

question = "What is the latest news affecting Apple (AAPL) stock?"
result = search_agent.invoke({"messages": [{"role": "user", "content": question}]})

for message in result["messages"]:
    message.pretty_print()