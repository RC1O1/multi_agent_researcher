from langgraph.graph import StateGraph, END
from state import ResearchState
from agents.planner import planner_agent
from agents.researcher import researcher_agent
from agents.analyzer import analyzer_agent
from agents.writer import writer_agent


def should_continue(state: ResearchState) -> str:
    iteration = state.get("iteration", 0)
    max_iter = state.get("max_iterations", 2)
    results_count = len(state.get("search_results", []))

    if iteration >= max_iter or results_count >= 10:
        print(f"\n⚡ ROUTER: Sufficient data gathered ({results_count} results). Moving to analysis.")
        return "analyze"
    else:
        print(f"\n⚡ ROUTER: Iteration {iteration}/{max_iter}. Continuing research...")
        return "research_more"


def build_research_graph() -> StateGraph:
    graph = StateGraph(ResearchState)

    graph.add_node("planner",    planner_agent)
    graph.add_node("researcher", researcher_agent)
    graph.add_node("analyzer",   analyzer_agent)
    graph.add_node("writer",     writer_agent)

    graph.set_entry_point("planner")
    graph.add_edge("planner", "researcher")

    graph.add_conditional_edges(
        "researcher",
        should_continue,
        {
            "analyze":       "analyzer",
            "research_more": "researcher"
        }
    )

    graph.add_edge("analyzer", "writer")
    graph.add_edge("writer",   END)

    return graph.compile()
