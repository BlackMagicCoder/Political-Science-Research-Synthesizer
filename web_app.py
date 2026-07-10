import streamlit as st
from dotenv import load_dotenv

from services.llm_service import create_llm, build_research_chain
from services.prompt_service import format_sources
from services.search_service import search_web
from services.agent_service import run_agent_research
from services.analysis_service import analyze_perspective_balance, suggest_followup_questions


load_dotenv()

st.set_page_config(
    page_title="PolSci Research Synthesizer",
    page_icon="🏛",
    layout="wide"
)

st.markdown("""
<style>

.main .block-container {
    max-width: 1100px;
    padding-top: 1.5rem;
    padding-bottom: 2rem;
}

.hero {
    text-align: center;
    padding-top: 1rem;
    padding-bottom: 1.8rem;
}

.hero h1 {
    font-size: 48px;
    margin-bottom: 0.3rem;
}

.subtitle {
    font-size: 18px;
    opacity: 0.75;
}

.stButton button {
    height: 46px;
    border-radius: 14px;
    font-size: 16px;
    transition: 0.2s;
}

.stButton button:hover {
    transform: translateY(-1px);
}

button[kind="primary"] {
    background: #4b4a4aab !important;
    color: white !important;
    border: 1px solid #6b6a6a !important;
    font-weight: 700 !important;
    box-shadow: 0 6px 18px rgba(75, 74, 74, 0.22) !important;
}

button[kind="primary"]:hover {
    background: #3f3e3e !important;
    border-color: #7a7979 !important;
    color: white !important;
}

[data-testid="stTextArea"] textarea {
    border-radius: 18px !important;
    border: 1px solid #4b5563 !important;
    box-shadow: none !important;
    outline: none !important;
}

[data-testid="stTextArea"] textarea:focus,
[data-testid="stTextArea"] textarea:focus-visible,
[data-testid="stTextArea"] textarea:hover {
    border: 1px solid #4b5563 !important;
    box-shadow: 0 0 0 1px #4b5563 !important;
    outline: none !important;
}

[data-baseweb="textarea"],
[data-baseweb="textarea"]:focus-within {
    border-color: #4b5563 !important;
    box-shadow: none !important;
}

</style>
""", unsafe_allow_html=True)

for key, default in [
    ("result", None),
    ("question", ""),
    ("sources", []),
    ("mode", "⚡ Fast Research"),
    ("balance", ""),
    ("followup_questions", []),
]:
    if key not in st.session_state:
        st.session_state[key] = default

st.markdown("""
<div class="hero">

# 🏛 Political Science Research Synthesizer

<div class="subtitle">
Synthesize political topics from multiple perspectives — powered by AI agent research.
</div>

</div>
""", unsafe_allow_html=True)

mode = st.radio(
    "Research mode",
    ["⚡ Fast Research", "🧠 Agent Research"],
    horizontal=True
)

question = st.text_area(
    "Research question",
    value=st.session_state.question,
    placeholder="Ask a political research question...",
    height=110,
    label_visibility="collapsed"
)

st.markdown("#### Try examples")

c1, c2, c3 = st.columns(3)

with c1:
    if st.button("EU migration policy", use_container_width=True):
        st.session_state.question = "What are the positions of EU parties on migration policy?"
        st.rerun()

with c2:
    if st.button("NATO expansion debate", use_container_width=True):
        st.session_state.question = "What are the main arguments for and against NATO expansion?"
        st.rerun()

with c3:
    if st.button("Climate policy politics", use_container_width=True):
        st.session_state.question = "How do different political parties approach climate change legislation?"
        st.rerun()

left_space, button_col, right_space = st.columns([1.2, 1, 1.2])

with button_col:
    start = st.button(
        "🚀 Start Research",
        use_container_width=True,
        type="primary"
    )

if start:
    if not question.strip():
        st.warning("Please enter a research question.")
    else:
        st.session_state.question = question
        st.session_state.mode = mode
        st.session_state.result = None
        st.session_state.sources = []
        st.session_state.balance = ""
        st.session_state.followup_questions = []

        llm = create_llm()

        if mode == "⚡ Fast Research":
            try:
                with st.status("Running fast research...", expanded=True) as status:
                    st.write("Searching sources...")
                    search_results = search_web(question)
                    st.session_state.sources = search_results

                    if not search_results:
                        st.session_state.result = "No search results found. Please try rephrasing your question."
                        status.update(label="Search returned no results", state="error")
                    else:
                        st.write(f"{len(search_results)} sources found")
                        st.write("Generating report...")

                        chain = build_research_chain(llm)
                        result = chain.invoke({
                            "question": question,
                            "sources": format_sources(search_results),
                        })
                        st.session_state.result = result

                        st.write("Analyzing perspective balance...")
                        st.session_state.balance = analyze_perspective_balance(
                            question, search_results, llm
                        )

                        st.write("Generating follow-up questions...")
                        st.session_state.followup_questions = suggest_followup_questions(
                            question, result, llm
                        )

                        status.update(label="Research completed", state="complete")
            except Exception as e:
                st.error(f"Research failed: {e}")

        elif mode == "🧠 Agent Research":
            try:
                with st.status("Running agent research...", expanded=True) as status:
                    st.write("Agent planning search strategy...")
                    result, sources = run_agent_research(question)
                    st.session_state.result = result
                    st.session_state.sources = sources

                    st.write("Analyzing perspective balance...")
                    st.session_state.balance = analyze_perspective_balance(
                        question, sources, llm
                    )

                    st.write("Generating follow-up questions...")
                    st.session_state.followup_questions = suggest_followup_questions(
                        question, result, llm
                    )

                    status.update(label="Agent research completed", state="complete")
            except Exception as e:
                st.error(f"Agent research failed: {e}")

if st.session_state.result:
    st.divider()

    if st.session_state.mode == "⚡ Fast Research":
        left, right = st.columns([2.4, 1])

        with left:
            st.markdown("## Research Report")

            if st.session_state.balance:
                st.info(f"🌐 **Perspective Balance:** {st.session_state.balance}")

            st.markdown(st.session_state.result)

            st.download_button(
                "⬇ Download Report",
                st.session_state.result,
                "polsci_research_report.md",
                mime="text/markdown",
                type="primary"
            )

            if st.session_state.followup_questions:
                st.markdown("#### Continue your research")
                for fq in st.session_state.followup_questions:
                    if st.button(fq, use_container_width=True):
                        st.session_state.question = fq
                        st.rerun()

        with right:
            st.markdown("## Sources")
            for index, source in enumerate(st.session_state.sources, start=1):
                with st.container(border=True):
                    st.markdown(f"**{index}. {source.get('title')}**")
                    st.link_button("Open", source.get("url"))
                    st.caption(source.get("snippet"))

    else:
        left, right = st.columns([2.4, 1])

        with left:
            st.markdown("## Agent Research Report")

            if st.session_state.balance:
                st.info(f"🌐 **Perspective Balance:** {st.session_state.balance}")

            st.markdown(st.session_state.result)

            st.download_button(
                "⬇ Download Agent Report",
                st.session_state.result,
                "polsci_agent_report.md",
                mime="text/markdown",
                type="primary"
            )

            if st.session_state.followup_questions:
                st.markdown("#### Continue your research")
                for fq in st.session_state.followup_questions:
                    if st.button(fq, use_container_width=True):
                        st.session_state.question = fq
                        st.rerun()

        with right:
            if st.session_state.sources:
                st.markdown("## Sources")
                for index, source in enumerate(st.session_state.sources, start=1):
                    with st.container(border=True):
                        st.markdown(f"**{index}. {source.get('title')}**")
                        st.link_button("Open", source.get("url"))
                        st.caption(source.get("snippet"))
