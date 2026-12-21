import pytest

from app import graph


class FakeRouter:
    def __init__(self, choice):
        self.choice = choice

    def invoke(self, _):
        return graph.Route(next=self.choice)


@pytest.mark.parametrize("choice, state, expected", [
    ("doc_writer_agent", {}, "read_portfolio_agent"),
    ("doc_writer_agent", {"portfolio_data": "{}"}, "search_agent"),
    ("doc_writer_agent", {"portfolio_data": "{}", "research": "x"}, "doc_writer_agent"),
    ("search_agent", {"research": "x"}, "FINISH"),
    ("search_agent", {"portfolio_data": "Error: no file"}, "FINISH"),
])
def test_routing(monkeypatch, choice, state, expected):
    monkeypatch.setattr(graph, "router", FakeRouter(choice))
    result = graph.team_supervisor({"request": "test", **state})
    assert result["next"] == expected