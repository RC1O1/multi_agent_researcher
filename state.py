from typing import TypedDict, Annotated, List
import operator


class ResearchState(TypedDict):
    """Shared state passed between all agents in the graph."""
    topic: str                                          # Original research topic
    sub_questions: List[str]                            # Planner's decomposed questions
    search_results: Annotated[List[dict], operator.add] # Accumulated search results
    analysis: str                                       # Analyzer's synthesis
    final_report: str                                   # Writer's final output
    iteration: int                                      # Loop counter
    max_iterations: int                                 # Safety limit