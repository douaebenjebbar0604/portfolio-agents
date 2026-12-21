from app.graph import graph

inputs = {"request": "Write a report on my portfolio",
          "portfolio_path": "data/portfolio.json"}

for step in graph.stream(inputs, stream_mode="updates"):
    for node, update in step.items():
        print(f"\n--- {node} ---")
        for value in update.values():
            print(value)