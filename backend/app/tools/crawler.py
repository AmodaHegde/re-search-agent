from firecrawl import AsyncFirecrawl
from langchain_core.tools import tool

from app.core.config import settings

_firecrawl = (
    AsyncFirecrawl(api_key=settings.firecrawl_api_key)
    if settings.firecrawl_api_key
    else None
)


@tool("scrape_webpage")
async def scrape_webpage_tool(url: str) -> str:
    """Scrape a specific URL (e.g., official product, pricing, or careers page) into clean Markdown."""
    if _firecrawl is None:
        return "Scrape skipped: FIRECRAWL_API_KEY is not configured. Use web_search instead."

    try:
        doc = await _firecrawl.scrape(url=url, formats=["markdown"])
        markdown = getattr(doc, "markdown", None) or ""
        if not markdown:
            return f"No readable markdown extracted from {url}."
        return f"URL: {url}\n\n{markdown[: settings.max_scraped_chars]}"
    except Exception as exc:
        return f"Failed to scrape {url} ({type(exc).__name__}): {exc}"