import os
from dotenv import load_dotenv
from graph import build_research_graph

load_dotenv()


def run_research(topic: str, max_iterations: int = 1) -> str:
    """
    Run the multi-agent research pipeline on a given topic.

    Args:
        topic: The research subject
        max_iterations: How many research loops to allow (more = deeper but slower)

    Returns:
        The final research report as a string
    """
    print(f"\n{'='*60}")
    print(f"🚀 STARTING RESEARCH: {topic}")
    print(f"{'='*60}")

    # Build the graph
    app = build_research_graph()

    # Initial state
    initial_state = {
        "topic":          topic,
        "sub_questions":  [],
        "search_results": [],
        "analysis":       "",
        "final_report":   "",
        "iteration":      0,
        "max_iterations": max_iterations
    }

    # Run the graph
    final_state = app.invoke(initial_state)

    print(f"\n{'='*60}")
    print("📄 FINAL REPORT")
    print(f"{'='*60}\n")
    print(final_state["final_report"])

    return final_state["final_report"]


if __name__ == "__main__":
    # Example usage
    topic = input("Enter research topic: ").strip()
    if not topic:
        topic = "The impact of large language models on software development"

    report = run_research(topic=topic, max_iterations=1)

    # Optionally save to file
    with open("research_report.md", "w") as f:
        f.write(f"# Research Report: {topic}\n\n")
        f.write(report)
    print("\n💾 Report saved to research_report.md")