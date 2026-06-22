from tavily import TavilyClient
import os


def web_search(query: str, max_results: int = 5) -> list[dict]:
    """
    Search the web using Tavily and return structured results.

    Args:
        query: Search query string
        max_results: Number of results to return

    Returns:
        List of dicts with 'title', 'url', 'content' keys
    """
    client = TavilyClient(api_key=os.getenv("TAVILY_API_KEY"))

    response = client.search(
        query=query,
        search_depth="advanced",
        max_results=max_results
    )

    results = []
    for r in response.get("results", []):
        results.append({
            "title": r.get("title", ""),
            "url": r.get("url", ""),
            "content": r.get("content", "")
        })

    return results