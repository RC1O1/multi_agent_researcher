from langchain_openai import ChatOpenAI
from langchain_core.messages import SystemMessage, HumanMessage
from state import ResearchState


def analyzer_agent(state: ResearchState) -> dict:
    """
    Synthesizes raw search results into a structured analysis.
    """
    llm = ChatOpenAI(model="gpt-4o-mini", temperature=0.2)

    # Format results for the prompt
    results_text = ""
    for i, r in enumerate(state["search_results"], 1):
        results_text += f"\n[Source {i}] {r['title']}\n"
        results_text += f"URL: {r['url']}\n"
        results_text += f"Question: {r.get('source_question', 'N/A')}\n"
        results_text += f"Content: {r['content'][:500]}...\n"
        results_text += "-" * 40

    system_prompt = """You are a research analyst. Analyze the provided search results 
and synthesize them into a clear, structured analysis. 

Your analysis should:
1. Identify key themes and patterns
2. Note agreements and contradictions between sources  
3. Highlight the most important findings
4. Flag any gaps in the information

Be objective, thorough, and cite specific sources when making claims."""

    messages = [
        SystemMessage(content=system_prompt),
        HumanMessage(content=f"""
Topic: {state['topic']}

Sub-questions explored:
{chr(10).join(f"- {q}" for q in state['sub_questions'])}

Search Results:
{results_text}

Please provide a thorough synthesis of these findings.
""")
    ]

    print("\n🧠 ANALYZER: Synthesizing research findings...")
    response = llm.invoke(messages)
    print("   ✅ Analysis complete")

    return {"analysis": response.content}