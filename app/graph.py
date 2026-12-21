import json
from typing import Literal, TypedDict

from langgraph.graph import END, START, StateGraph
from pydantic import BaseModel

from app.agents import doc_writer_agent, read_portfolio_agent, search_agent
from app.config import get_llm


class State(TypedDict, total=False):
    request: str
    portfolio_path: str
    portfolio_data: str
    portfolio_summary: str
    research: str
    report: str
    next: str


class Route(BaseModel):
    next: Literal["read_portfolio_agent", "search_agent", "doc_writer_agent", "FINISH"]


router = get_llm().with_structured_output(Route, method="json_schema")

SUPERVISOR_PROMPT = """You supervise a team. Choose the next step.
- read_portfolio_agent: questions about the user's portfolio
- search_agent: market news or information from the web
- doc_writer_agent: only when the user asks for a report
- FINISH: the request has been answered
Agents already used: {done}
User request: {request}"""


def ask(agent, content):
    return agent.invoke({"messages": [{"role": "user", "content": content}]})["messages"]


def team_supervisor(state: State):
    if state.get("report") or state.get("portfolio_data", "").startswith("Error"):
        return {"next": "FINISH"}

    outputs = {"read_portfolio_agent": "portfolio_data", "search_agent": "research"}
    done = [name for name, key in outputs.items() if state.get(key)]
    choice = router.invoke(
        SUPERVISOR_PROMPT.format(done=done, request=state["request"])
    ).next

    # Guardrails: a report needs both inputs, and no agent runs twice
    if choice == "doc_writer_agent":
        missing = [name for name in outputs if name not in done]
        if missing:
            choice = missing[0]
    elif choice in done:
        choice = "FINISH"
    return {"next": choice}


def portfolio_node(state: State):
    messages = ask(read_portfolio_agent,
                   f"Analyze the portfolio at {state['portfolio_path']}")
    data = next((m.content for m in messages if m.type == "tool"),
                "Error: portfolio was not read")
    return {"portfolio_data": data, "portfolio_summary": messages[-1].content}


def search_node(state: State):
    question = state["request"]
    data = state.get("portfolio_data")
    if data:
        symbols = ", ".join(h["symbol"] for h in json.loads(data)["holdings"])
        question += f"\nHoldings: {symbols}. Find recent news and current prices."
    return {"research": ask(search_agent, question)[-1].content}


def writer_node(state: State):
    content = (f"Request: {state['request']}\n\n"
               f"Portfolio:\n{state['portfolio_data']}\n\n"
               f"Market research:\n{state['research']}")
    return {"report": ask(doc_writer_agent, content)[-1].content}


builder = StateGraph(State)
builder.add_node("team_supervisor", team_supervisor)
builder.add_node("read_portfolio_agent", portfolio_node)
builder.add_node("search_agent", search_node)
builder.add_node("doc_writer_agent", writer_node)

builder.add_edge(START, "team_supervisor")
builder.add_conditional_edges(
    "team_supervisor",
    lambda state: state["next"],
    {"read_portfolio_agent": "read_portfolio_agent",
     "search_agent": "search_agent",
     "doc_writer_agent": "doc_writer_agent",
     "FINISH": END},
)
for worker in ("read_portfolio_agent", "search_agent", "doc_writer_agent"):
    builder.add_edge(worker, "team_supervisor")

graph = builder.compile()