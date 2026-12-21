import json
from pathlib import Path

from langchain.tools import tool

REQUIRED = {"symbol", "sector", "quantity", "purchase_price",
            "total_invested", "purchase_date"}


def load_portfolio(path: str) -> dict:
    """Load a portfolio file, validate it and compute allocation by invested amount."""
    holdings = json.loads(Path(path).read_text(encoding="utf-8"))
    if not isinstance(holdings, list) or not holdings:
        raise ValueError("Portfolio must be a non-empty list of holdings.")

    for h in holdings:
        missing = REQUIRED - h.keys()
        if missing:
            raise ValueError(f"Holding is missing fields: {sorted(missing)}")

    total = sum(h["total_invested"] for h in holdings)
    if total <= 0:
        raise ValueError("Total invested must be positive.")

    sectors = {}
    for h in holdings:
        h["weight_pct"] = round(h["total_invested"] / total * 100, 2)
        sectors[h["sector"]] = sectors.get(h["sector"], 0) + h["total_invested"]

    return {
        "holdings": holdings,
        "total_invested": round(total, 2),
        "sector_weights_pct": {s: round(v / total * 100, 2) for s, v in sectors.items()},
    }


@tool
def read_portfolio(path: str) -> str:
    """Read an investment portfolio JSON file and return its holdings and allocation."""
    try:
        return json.dumps(load_portfolio(path))
    except (OSError, ValueError) as e:
        return f"Error reading portfolio: {e}"