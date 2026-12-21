import pytest

from app.portfolio import load_portfolio, read_portfolio


def test_totals_and_weights():
    p = load_portfolio("data/portfolio.json")
    assert p["total_invested"] == pytest.approx(22510.41)
    assert sum(h["weight_pct"] for h in p["holdings"]) == pytest.approx(100, abs=0.1)


def test_missing_file_returns_error():
    result = read_portfolio.invoke({"path": "data/nope.json"})
    assert result.startswith("Error")