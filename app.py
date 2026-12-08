import streamlit as st

from agents import build_reader_agent, build_search_agent, writer_chain, critic_chain
from tools import web_search

st.set_page_config(page_title="Multi-Agent Research Assistant", page_icon="🔎", layout="wide")

# ---------- Sidebar ----------
with st.sidebar:
    st.title("🔎 Research Assistant")
    st.caption("Four agents, one report.")
    st.markdown(
        """
**Pipeline**
1. 🔍 **Search Agent** finds sources
2. 📄 **Reader Agent** scrapes the top pages
3. ✍️ **Writer** drafts the report
4. 🧐 **Critic** reviews the draft
"""
    )
    if st.button("Clear results", use_container_width=True):
        st.session_state.pop("state", None)
        st.session_state.pop("topic", None)
        st.rerun()

# ---------- Main ----------
st.title("Multi-Agent Research Assistant")
st.write("Enter a topic and the agents will search, read, write and review a report for you.")

with st.form("topic_form"):
    topic_input = st.text_input("Research topic", placeholder="e.g. Impact of generative AI on data analyst jobs")
    submitted = st.form_submit_button("Run research", type="primary")


def run_pipeline_with_ui(topic: str) -> dict:
    """Same steps as pipeline.py, but each step reports progress to the UI."""
    state = {}

    # Step 1 - Search
    with st.status("Step 1 - Search Agent is working...", expanded=False) as status:
        search_agent = build_search_agent()
        search_agent.invoke(
            {"messages": [("user", f"find recent, reliable and detailed information about: {topic}")]}
        )
        state["search_results"] = web_search.invoke(topic)
        status.update(label="Step 1 - Search complete", state="complete")

    # Step 2 - Reader
    with st.status("Step 2 - Reader Agent is scraping top resources...", expanded=False) as status:
        reader_agent = build_reader_agent()
        reader_result = reader_agent.invoke(
            {
                "messages": [
                    (
                        "user",
                        f"Based on the following search result about {topic}, "
                        f"Find the 3 most relevant URLs and scrape each one using your tool.\n\n"
                        f"Search Results:\n{state['search_results']}",
                    )
                ]
            }
        )
        state["scraped_results"] = reader_result["messages"][-1].text
        status.update(label="Step 2 - Scraping complete", state="complete")

    research_combined = (
        f"SEARCH RESULTS \n: {state['search_results']}\n\n"
        f"DETAILED SCRAPED CONTENT \n: {state['scraped_results']}\n\n"
    )

    # Step 3 - Writer
    with st.status("Step 3 - Writer is drafting the report...", expanded=False) as status:
        state["report"] = writer_chain.invoke({"topic": topic, "research": research_combined})
        status.update(label="Step 3 - Report drafted", state="complete")

    # Step 4 - Critic
    with st.status("Step 4 - Critic is reviewing...", expanded=False) as status:
        state["feedback"] = critic_chain.invoke(
            {"report": state["report"], "research": research_combined}
        )
        status.update(label="Step 4 - Review complete", state="complete")

    return state


if submitted:
    if not topic_input.strip():
        st.warning("Please enter a topic first.")
    else:
        try:
            st.session_state["topic"] = topic_input.strip()
            st.session_state["state"] = run_pipeline_with_ui(topic_input.strip())
        except Exception as e:
            st.error(f"Something went wrong while running the pipeline: {e}")

# ---------- Results (kept in session_state so they survive reruns) ----------
state = st.session_state.get("state")
if state:
    st.divider()
    st.subheader(f"Results for: {st.session_state.get('topic', '')}")

    tab_report, tab_feedback, tab_search, tab_scraped = st.tabs(
        ["📝 Final Report", "🧐 Critic Feedback", "🔍 Search Results", "📄 Scraped Content"]
    )

    with tab_report:
        st.markdown(state["report"])
        st.download_button(
            "Download report (.md)",
            data=str(state["report"]),
            file_name="research_report.md",
            mime="text/markdown",
        )

    with tab_feedback:
        st.markdown(state["feedback"])

    with tab_search:
        st.markdown(str(state["search_results"]))

    with tab_scraped:
        st.markdown(str(state["scraped_results"]))