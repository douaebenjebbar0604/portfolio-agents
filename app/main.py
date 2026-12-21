import argparse
from datetime import datetime
from pathlib import Path

from app.graph import graph


def main():
    parser = argparse.ArgumentParser(description="Multi-agent portfolio assistant")
    parser.add_argument("request", help="Your question or task")
    parser.add_argument("--portfolio", default="data/portfolio.json",
                        help="Path to the portfolio JSON file")
    args = parser.parse_args()

    state = {"request": args.request, "portfolio_path": args.portfolio}
    for step in graph.stream(state, stream_mode="updates"):
        for node, update in step.items():
            print(f"[done] {node}")
            state.update(update)

    if state.get("portfolio_data", "").startswith("Error"):
        print(state["portfolio_data"])
    elif state.get("report"):
        path = Path("reports") / f"report_{datetime.now():%Y%m%d_%H%M%S}.md"
        path.parent.mkdir(exist_ok=True)
        path.write_text(state["report"], encoding="utf-8")
        print(f"\nReport saved to {path}")
    else:
        answers = [state.get("portfolio_summary"), state.get("research")]
        print("\n\n".join(a for a in answers if a)
              or "I can only help with portfolio and market questions.")


if __name__ == "__main__":
    main()