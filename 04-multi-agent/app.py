import time
from typing import Any, Dict

import streamlit as st

from agent import build_reader_agent, build_search_agent, critic_prompt_chain, writer_chain
from tools import web_search


st.set_page_config(
    page_title="ResearchMind · Multi-Agent Studio",
    page_icon="🧠",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
<style>
:root {
  --bg: #0b1020;
  --bg-soft: #111833;
  --card: #131b3a;
  --text: #e9eeff;
  --muted: #aeb8db;
  --primary: #7c5cff;
  --accent: #23d5ab;
  --border: rgba(255,255,255,0.10);
}

html, body, [class*="css"]  { font-family: Inter, Segoe UI, sans-serif; }
.stApp {
  background:
    radial-gradient(1200px 700px at 0% -10%, rgba(124,92,255,0.22), transparent),
    radial-gradient(900px 500px at 100% 110%, rgba(35,213,171,0.16), transparent),
    var(--bg);
  color: var(--text);
}
.block-container { max-width: 1260px; padding-top: 1.5rem; }
#MainMenu, footer, header { visibility: hidden; }

.hero {
  background: linear-gradient(135deg, rgba(124,92,255,0.16), rgba(35,213,171,0.10));
  border: 1px solid var(--border);
  border-radius: 18px;
  padding: 1.4rem 1.6rem;
  margin-bottom: 1rem;
}
.hero h1 { margin: 0; font-size: clamp(1.8rem, 4vw, 2.8rem); line-height: 1.1; }
.hero p { margin: .35rem 0 0 0; color: var(--muted); }

.panel {
  background: rgba(19,27,58,0.75);
  border: 1px solid var(--border);
  border-radius: 16px;
  padding: 1rem;
}

.kpi {
  background: rgba(255,255,255,0.03);
  border: 1px solid var(--border);
  border-radius: 12px;
  padding: .7rem .9rem;
}
.kpi .k { color: var(--muted); font-size: 0.78rem; }
.kpi .v { color: var(--text); font-size: 1.05rem; font-weight: 700; margin-top: .15rem; }

.step {
  border: 1px solid var(--border);
  border-radius: 12px;
  padding: .75rem .85rem;
  margin-bottom: .55rem;
  background: rgba(255,255,255,0.02);
}
.step.running { border-color: rgba(124,92,255,0.55); background: rgba(124,92,255,0.10); }
.step.done { border-color: rgba(35,213,171,0.60); background: rgba(35,213,171,0.10); }
.step .t { font-weight: 650; }
.step .d { color: var(--muted); font-size: .84rem; }

.badge { display: inline-block; border-radius: 999px; padding: .15rem .55rem; font-size: .68rem; font-weight: 650; }
.badge.wait { background: rgba(255,255,255,0.08); color: var(--muted); }
.badge.run { background: rgba(124,92,255,0.22); color: #cec4ff; }
.badge.ok { background: rgba(35,213,171,0.22); color: #9ef0db; }

.stButton > button {
  border-radius: 10px !important;
  border: 0 !important;
  font-weight: 700 !important;
  background: linear-gradient(135deg, #7c5cff, #23d5ab) !important;
  color: white !important;
}

.notice { color: var(--muted); font-size: .78rem; margin-top: 1rem; text-align: center; }
</style>
""",
    unsafe_allow_html=True,
)


def get_last_content(result: Dict[str, Any]) -> str:
    try:
        msg = result["messages"][-1]
        return getattr(msg, "content", str(msg))
    except Exception:
        return str(result)


def step_state(step_key: str, results: Dict[str, str], running: bool) -> str:
    order = ["search", "reader", "writer", "critic"]
    if step_key in results:
        return "done"
    if not running:
        return "waiting"
    for key in order:
        if key not in results:
            return "running" if key == step_key else "waiting"
    return "waiting"


def render_step(title: str, desc: str, state: str) -> None:
    badge_map = {
        "waiting": ('<span class="badge wait">WAITING</span>', ""),
        "running": ('<span class="badge run">RUNNING</span>', "running"),
        "done": ('<span class="badge ok">DONE</span>', "done"),
    }
    badge, cls = badge_map.get(state, ("", ""))
    st.markdown(
        f"""
<div class="step {cls}">
  <div style="display:flex;justify-content:space-between;align-items:center;gap:.6rem;">
    <div class="t">{title}</div>
    <div>{badge}</div>
  </div>
  <div class="d">{desc}</div>
</div>
""",
        unsafe_allow_html=True,
    )


if "results" not in st.session_state:
    st.session_state.results = {}
if "running" not in st.session_state:
    st.session_state.running = False
if "done" not in st.session_state:
    st.session_state.done = False
if "last_error" not in st.session_state:
    st.session_state.last_error = ""

st.markdown(
    """
<div class="hero">
  <h1>🧠 ResearchMind · Multi-Agent Studio</h1>
  <p>Search → Read → Write → Critique pipeline with cleaner UI and stronger error handling.</p>
</div>
""",
    unsafe_allow_html=True,
)

left, right = st.columns([6, 4], gap="large")

with left:
    st.markdown('<div class="panel">', unsafe_allow_html=True)
    st.subheader("Start a research run")
    topic = st.text_input("Topic", placeholder="e.g. Impact of AI on software engineering jobs", key="topic_input")
    run_btn = st.button("Run Pipeline", use_container_width=True)

    c1, c2, c3 = st.columns(3)
    with c1:
        st.markdown('<div class="kpi"><div class="k">Search</div><div class="v">Web + Tool</div></div>', unsafe_allow_html=True)
    with c2:
        st.markdown('<div class="kpi"><div class="k">Writer</div><div class="v">Structured Report</div></div>', unsafe_allow_html=True)
    with c3:
        st.markdown('<div class="kpi"><div class="k">Critic</div><div class="v">Quality Feedback</div></div>', unsafe_allow_html=True)

    if st.session_state.last_error:
        st.error(st.session_state.last_error)

    st.markdown('</div>', unsafe_allow_html=True)

with right:
    st.markdown('<div class="panel">', unsafe_allow_html=True)
    st.subheader("Pipeline Status")
    r = st.session_state.results
    render_step("01 · Search Agent", "Find reliable, recent information.", step_state("search", r, st.session_state.running))
    render_step("02 · Reader Agent", "Pick best URL and scrape deep content.", step_state("reader", r, st.session_state.running))
    render_step("03 · Writer Chain", "Generate polished research report.", step_state("writer", r, st.session_state.running))
    render_step("04 · Critic Chain", "Audit strengths, weaknesses, verdict.", step_state("critic", r, st.session_state.running))
    st.markdown('</div>', unsafe_allow_html=True)

if run_btn:
    if not topic.strip():
        st.warning("Please enter a topic first.")
    else:
        st.session_state.results = {}
        st.session_state.running = True
        st.session_state.done = False
        st.session_state.last_error = ""
        st.rerun()

if st.session_state.running and not st.session_state.done:
    results: Dict[str, str] = {}
    topic_val = st.session_state.topic_input.strip()

    try:
        with st.spinner("🔎 Running Search Agent..."):
            search_agent = build_search_agent()
            try:
                sr = search_agent.invoke({"messages": [("user", f"Find recent, reliable and detailed information about: {topic_val}")]})
                results["search"] = get_last_content(sr)
            except Exception:
                results["search"] = web_search.invoke({"query": topic_val})
            st.session_state.results = dict(results)

        with st.spinner("📄 Running Reader Agent..."):
            reader_agent = build_reader_agent()
            rr = reader_agent.invoke({
                "messages": [(
                    "user",
                    f"Based on the following search results about '{topic_val}', pick the most relevant URL and scrape it for deeper content.\n\nSearch Results:\n{results['search'][:1200]}"
                )]
            })
            results["reader"] = get_last_content(rr)
            st.session_state.results = dict(results)

        with st.spinner("✍️ Generating Report..."):
            research_combined = f"SEARCH RESULTS:\n{results['search']}\n\nDETAILED SCRAPED CONTENT:\n{results['reader']}"
            results["writer"] = writer_chain.invoke({"topic": topic_val, "research": research_combined})
            st.session_state.results = dict(results)

        with st.spinner("🧐 Running Critic..."):
            results["critic"] = critic_prompt_chain.invoke({"report": results["writer"]})
            st.session_state.results = dict(results)

        st.session_state.running = False
        st.session_state.done = True
        st.rerun()

    except Exception as e:
        st.session_state.running = False
        st.session_state.done = False
        st.session_state.last_error = f"Pipeline failed: {e}"
        st.rerun()

r = st.session_state.results
if r:
    st.markdown("---")
    st.subheader("Outputs")
    tabs = st.tabs(["📝 Final Report", "🧐 Critique", "🔍 Search Raw", "📄 Reader Raw"])

    with tabs[0]:
        if "writer" in r:
            st.markdown(r["writer"])
            st.download_button(
                label="Download report (.md)",
                data=r["writer"],
                file_name=f"research_report_{int(time.time())}.md",
                mime="text/markdown",
            )
        else:
            st.info("Report not generated yet.")

    with tabs[1]:
        if "critic" in r:
            st.markdown(r["critic"])
        else:
            st.info("Critique not generated yet.")

    with tabs[2]:
        st.code(r.get("search", "No search output yet."), language="text")

    with tabs[3]:
        st.code(r.get("reader", "No reader output yet."), language="text")

st.markdown('<div class="notice">ResearchMind · Streamlit UI refresh · Multi-agent workflow</div>', unsafe_allow_html=True)