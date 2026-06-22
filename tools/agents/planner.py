from langchain_openai import ChatOpenAI
from langchain_core.messages import SystemMessage, HumanMessage
from state import ResearchState
import json


def planner_agent(state: ResearchState) -> dict:
    """
    Breaks the research topic into focused sub-questions.
    """
    llm = ChatOpenAI(model="gpt-4o-mini", temperature=0.3)

    system_prompt = """You are a research strategist. Your job is to decompose a broad 
research topic into 3-5 specific, focused sub-questions that together will 
comprehensively cover the topic. Return ONLY a JSON array of strings, no explanation.

Example output:
["What is X?", "How does X work?", "What are the applications of X?"]"""

    messages = [
        SystemMessage(content=system_prompt),
        HumanMessage(content=f"Research topic: {state['topic']}")
    ]

    response = llm.invoke(messages)

    try:
        # Parse JSON array from response
        text = response.content.strip()
        # Handle markdown code blocks if present
        if "```" in text:
            text = text.split("```")[1]
            if text.startswith("json"):
                text = text[4:]
        sub_questions = json.loads(text.strip())
    except Exception:
        # Fallback: split by newlines
        sub_questions = [
            line.strip().lstrip("0123456789.-) ")
            for line in response.content.split("\n")
            if line.strip() and "?" in line
        ]

    print(f"\n📋 PLANNER: Generated {len(sub_questions)} sub-questions")
    for i, q in enumerate(sub_questions, 1):
        print(f"   {i}. {q}")

    return {
        "sub_questions": sub_questions,
        "iteration": state.get("iteration", 0)
    }