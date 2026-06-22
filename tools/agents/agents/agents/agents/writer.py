from langchain_openai import ChatOpenAI
from langchain_core.messages import SystemMessage, HumanMessage
from state import ResearchState


def writer_agent(state: ResearchState) -> dict:
    """
    Writes a polished final research report.
    """
    llm = ChatOpenAI(model="gpt-4o-mini", temperature=0.4)

    # Build source list
    unique_sources = {}
    for r in state["search_results"]:
        url = r.get("url", "")
        if url and url not in unique_sources:
            unique_sources[url] = r.get("title", url)

    sources_text = "\n".join(
        f"- [{title}]({url})" for url, title in list(unique_sources.items())[:10]
    )

    system_prompt = """You are a professional research writer. Transform the analysis 
into a well-structured, readable research report. 

Format the report with:
- An executive summary (2-3 sentences)
- Key findings (organized by theme)
- Detailed discussion
- Conclusions and implications
- Limitations of this research

Write in a clear, professional tone suitable for an educated general audience."""

    messages = [
        SystemMessage(content=system_prompt),
        HumanMessage(content=f"""
Research Topic: {state['topic']}

Research Questions Investigated:
{chr(10).join(f"{i+1}. {q}" for i, q in enumerate(state['sub_questions']))}

Analysis:
{state['analysis']}

Sources consulted:
{sources_text}

Please write a comprehensive research report.
""")
    ]

    print("\n✍️  WRITER: Drafting final report...")
    response = llm.invoke(messages)
    print("   ✅ Report complete")

    return {"final_report": response.content}