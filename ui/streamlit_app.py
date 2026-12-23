import tempfile
from datetime import datetime
from pathlib import Path

import streamlit as st

from app.graph import graph

st.set_page_config(page_title="Portfolio Agents", page_icon="📈", layout="wide")
st.title("📈 Portfolio Agents")
st.caption("A team of LangGraph agents that analyzes your portfolio. Not financial advice.")

with st.sidebar:
    st.header("Portfolio")
    uploaded = st.file_uploader("Upload a portfolio JSON", type="json")
    st.caption("Without an upload, data/portfolio.json is used.")
    st.header("Examples")
    st.markdown("- Write a report on my portfolio\n"
                "- What is my sector allocation?\n"
                "- What is the latest news about Microsoft?")

request = st.text_area("Your request", value="Write a report on my portfolio")

if st.button("Run agents", type="primary") and request.strip():
    if uploaded:
        tmp = Path(tempfile.gettempdir()) / "uploaded_portfolio.json"
        tmp.write_bytes(uploaded.getvalue())
        path = str(tmp)
    else:
        path = "data/portfolio.json"

    state = {"request": request, "portfolio_path": path}
    steps = []
    with st.status("Agents are working...", expanded=True) as status:
        try:
            for step in graph.stream(state, stream_mode="updates"):
                for node, update in step.items():
                    st.write(f"✅ {node}")
                    steps.append(node)
                    state.update(update)
            status.update(label="Done", state="complete", expanded=False)
        except Exception as e:
            status.update(label="Failed", state="error")
            st.error(f"Something went wrong: {e}")
            st.stop()
    st.session_state["result"] = {"state": state, "steps": steps}

result = st.session_state.get("result")
if result:
    state = result["state"]
    st.divider()
    if state.get("portfolio_data", "").startswith("Error"):
        st.error(state["portfolio_data"])
    elif state.get("report"):
        st.markdown(state["report"])
        st.download_button(
            "Download report (.md)",
            data=state["report"],
            file_name=f"report_{datetime.now():%Y%m%d_%H%M%S}.md",
            mime="text/markdown",
        )
    else:
        answers = [state.get("portfolio_summary"), state.get("research")]
        st.markdown("\n\n".join(a for a in answers if a)
                    or "I can only help with portfolio and market questions.")
    with st.expander("Agent trace"):
        st.write(" → ".join(result["steps"]))