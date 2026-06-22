import streamlit as st
import os
from dotenv import load_dotenv
from graph import build_research_graph

load_dotenv()

st.set_page_config(
    page_title="Multi-Agent Research Assistant",
    page_icon="🔬",
    layout="wide"
)

st.markdown("""
<style>
    .main { background-color: #0f1117; }
    .stApp { background: linear-gradient(135deg, #0f1117 0%, #1a1f2e 100%); }
    .hero-title {
        font-size: 3rem;
        font-weight: 800;
        background: linear-gradient(90deg, #6366f1, #8b5cf6, #a78bfa);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        text-align: center;
        padding: 1rem 0 0.2rem 0;
    }
    .hero-sub {
        text-align: center;
        color: #9ca3af;
        font-size: 1.1rem;
        margin-bottom: 2rem;
    }
    .agent-card {
        background: rgba(99, 102, 241, 0.08);
        border: 1px solid rgba(99, 102, 241, 0.2);
        border-radius: 12px;
        padding: 1rem 1.2rem;
        margin: 0.5rem 0;
        color: #e5e7eb;
    }
    .agent-card.active {
        border-color: #6366f1;
        background: rgba(99, 102, 241, 0.15);
        box-shadow: 0 0 20px rgba(99, 102, 241, 0.2);
    }
    .agent-card.done {
        border-color: #10b981;
        background: rgba(16, 185, 129, 0.08);
    }
    .report-box {
        background: rgba(255,255,255,0.04);
        border: 1px solid rgba(255,255,255,0.1);
        border-radius: 16px;
        padding: 2rem;
        color: #e5e7eb;
        line-height: 1.8;
    }
    .question-pill {
        display: inline-block;
        background: rgba(139, 92, 246, 0.15);
        border: 1px solid rgba(139, 92, 246, 0.3);
        border-radius: 20px;
        padding: 0.3rem 0.9rem;
        margin: 0.3rem;
        font-size: 0.85rem;
        color: #c4b5fd;
    }
    .stat-box {
        background: rgba(99,102,241,0.1);
        border-radius: 10px;
        padding: 1rem;
        text-align: center;
        border: 1px solid rgba(99,102,241,0.2);
    }
    .stat-num { font-size: 2rem; font-weight: 700; color: #818cf8; }
    .stat-label { font-size: 0.8rem; color: #9ca3af; }
    div[data-testid="stTextInput"] input {
        background: rgba(255,255,255,0.05) !important;
        border: 1px solid rgba(99,102,241,0.4) !important;
        border-radius: 10px !important;
        color: white !important;
        font-size: 1rem !important;
        padding: 0.75rem 1rem !important;
    }
    div[data-testid="stButton"] button {
        background: linear-gradient(90deg, #6366f1, #8b5cf6) !important;
        color: white !important;
        border: none !important;
        border-radius: 10px !important;
        font-size: 1rem !important;
        font-weight: 600 !important;
        width: 100% !important;
    }
</style>
""", unsafe_allow_html=True)


def render_agents(active=None, done=None):
    done = done or []
    agents = [
        ("planner",    "📋", "Planner",    "Breaks topic into sub-questions"),
        ("researcher", "🔍", "Researcher", "Searches the web"),
        ("analyzer",   "🧠", "Analyzer",   "Synthesizes findings"),
        ("writer",     "✍️",  "Writer",     "Writes final report"),
    ]
    cols = st.columns(4)
    for i, (key, icon, name, desc) in enumerate(agents):
        css = "done" if key in done else ("active" if key == active else "")
        status = "✅ Done" if key in done else ("⚡ Running..." if key == active else "⏳ Waiting")
        cols[i].markdown(f"""
<div class="agent-card {css}">
    <div style="font-size:1.5rem">{icon}</div>
    <div style="font-weight:700;color:#e5e7eb">{name}</div>
    <div style="font-size:0.8rem;color:#9ca3af">{desc}</div>
    <div style="font-size:0.8rem;margin-top:0.4rem;color:#a78bfa">{status}</div>
</div>""", unsafe_allow_html=True)


st.markdown('<div class="hero-title">🔬 Multi-Agent Research Assistant</div>', unsafe_allow_html=True)
st.markdown('<div class="hero-sub">Powered by LangGraph · Groq · Tavily</div>', unsafe_allow_html=True)
st.divider()

col1, col2 = st.columns([4, 1])
with col1:
    topic = st.text_input("Research Topic", placeholder="e.g. Quantum computing applications in cryptography", label_visibility="collapsed")
with col2:
    run_btn = st.button("🚀 Research", use_container_width=True)

st.markdown("#### Agent Pipeline")
render_agents()

if run_btn and topic.strip():
    st.divider()
    questions = []
    try:
        app = build_research_graph()
        initial_state = {
            "topic": topic,
            "sub_questions": [],
            "search_results": [],
            "analysis": "",
            "final_report": "",
            "iteration": 0,
            "max_iterations": 1
        }

        pipeline = st.empty()
        questions_area = st.empty()
        results_area = st.empty()
        report_area = st.empty()
        done_agents = []

        with st.spinner("🔬 Research in progress..."):
            for event in app.stream(initial_state):
                node = list(event.keys())[0]

                if node == "planner":
                    done_agents.append("planner")
                    questions = event["planner"].get("sub_questions", [])
                    pills = "".join(f'<span class="question-pill">❓ {q}</span>' for q in questions)
                    questions_area.markdown(f'<div style="margin:1rem 0"><div style="color:#9ca3af;font-size:0.9rem;margin-bottom:0.5rem">Sub-questions generated:</div>{pills}</div>', unsafe_allow_html=True)

                elif node == "researcher":
                    done_agents.append("researcher")
                    count = len(event["researcher"].get("search_results", []))
                    results_area.markdown(f'<div class="agent-card done">🔍 Retrieved <strong style="color:#10b981">{count} search results</strong> from the web</div>', unsafe_allow_html=True)

                elif node == "analyzer":
                    done_agents.append("analyzer")

                elif node == "writer":
                    done_agents.append("writer")
                    report = event["writer"].get("final_report", "")
                    words = len(report.split())

                    s1, s2, s3 = st.columns(3)
                    s1.markdown(f'<div class="stat-box"><div class="stat-num">{len(questions)}</div><div class="stat-label">Sub-questions</div></div>', unsafe_allow_html=True)
                    s2.markdown(f'<div class="stat-box"><div class="stat-num">{words}</div><div class="stat-label">Words in report</div></div>', unsafe_allow_html=True)
                    s3.markdown(f'<div class="stat-box"><div class="stat-num">4</div><div class="stat-label">Agents used</div></div>', unsafe_allow_html=True)

                    st.markdown("### 📄 Research Report")
                    report_area.markdown(f'<div class="report-box">{report.replace(chr(10), "<br>")}</div>', unsafe_allow_html=True)

                    st.download_button(
                        label="⬇️ Download Report as Markdown",
                        data=f"# Research Report: {topic}\n\n{report}",
                        file_name="research_report.md",
                        mime="text/markdown"
                    )

    except Exception as e:
        st.error(f"❌ Error: {str(e)}")

elif run_btn and not topic.strip():
    st.warning("⚠️ Please enter a research topic first.")

st.divider()
st.markdown('<div style="text-align:center;color:#4b5563;font-size:0.8rem">Built with LangGraph · Groq LLaMA · Tavily Search</div>', unsafe_allow_html=True)