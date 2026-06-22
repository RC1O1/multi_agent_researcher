from state import ResearchState
from tools.search import web_search


def researcher_agent(state: ResearchState) -> dict:
    """
    Searches the web for each sub-question and collects results.
    """
    all_results = []

    print(f"\n🔍 RESEARCHER: Searching {len(state['sub_questions'])} questions...")

    for question in state["sub_questions"]:
        print(f"   Searching: {question[:60]}...")
        results = web_search(query=question, max_results=3)

        # Tag each result with the source question
        for r in results:
            r["source_question"] = question
            all_results.append(r)

    print(f"   ✅ Found {len(all_results)} total results")

    return {
        "search_results": all_results,
        "iteration": state.get("iteration", 0) + 1
    }