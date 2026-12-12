from langchain_core.tools import tool
from tavily import AsyncTavilyClient

from app.core.config import settings

_tavily = AsyncTavilyClient(api_key=settings.tavily_api_key)


async def run_tavily_search(
    query: str,
    max_results: int = 5,
    include_domains: list[str] | None = None,
    runtime_config: dict | None = None,
) -> str:
    """Raw async helper usable both inside nodes and as an LLM tool."""
    api_key = (runtime_config or {}).get("tavily_api_key") or settings.tavily_api_key
    if not api_key:
        return "No search results: TAVILY_API_KEY is not configured."

    client = AsyncTavilyClient(api_key=api_key)
    kwargs: dict = {
        "query": query,
        "max_results": max_results,
        "search_depth": "basic",
    }
    if include_domains:
        kwargs["include_domains"] = include_domains

    response = await client.search(**kwargs)
    results = response.get("results", [])

    if not results:
        return "No results found."

    formatted = []
    for item in results:
        title = item.get("title", "Untitled")
        url = item.get("url", "")
        content = item.get("content", "").strip()
        formatted.append(f"### {title}\nURL: {url}\n{content}")

    output = "\n\n---\n\n".join(formatted)
    return output[: settings.max_scraped_chars]


@tool("web_search")
async def web_search_tool(query: str, max_results: int = 5) -> str:
    """Search the web for factual company information. Returns snippets with source URLs."""
    return await run_tavily_search(query=query, max_results=max_results)


def create_web_search_tool(runtime_config: dict | None = None):
    @tool("web_search")
    async def web_search(query: str, max_results: int = 5) -> str:
        """Search the web for factual company information. Returns snippets with source URLs."""
        return await run_tavily_search(
            query=query,
            max_results=max_results,
            runtime_config=runtime_config,
        )

    return web_search