from langgraph.graph import StateGraph, END
from state import ResearchState
from agents.planner import planner_agent
from agents.researcher import researcher_agent
from agents.analyzer import analyzer_agent
from agents.writer import writer_agent


def should_continue(state: ResearchState) -> str:
    """
    Conditional edge: decide whether to keep researching or move to analysis.
    If we've iterated enough or have sufficient results, proceed to analysis.
    """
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
    """Constructs and compiles the multi-agent research graph."""

    graph = StateGraph(ResearchState)

    # ── Add nodes ──────────────────────────────────────────────────
    graph.add_node("planner",    planner_agent)
    graph.add_node("researcher", researcher_agent)
    graph.add_node("analyzer",   analyzer_agent)
    graph.add_node("writer",     writer_agent)

    # ── Define edges ───────────────────────────────────────────────
    graph.set_entry_point("planner")

    graph.add_edge("planner", "researcher")

    # Conditional: after researching, check if we need more or can analyze
    graph.add_conditional_edges(
        "researcher",
        should_continue,
        {
            "analyze":       "analyzer",
            "research_more": "researcher"   # loop back for more searching
        }
    )

    graph.add_edge("analyzer", "writer")
    graph.add_edge("writer",   END)

    return graph.compile()