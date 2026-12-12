from app.agents.workers.base_worker import run_bounded_worker
from app.schemas.graph_state import ResearchState
from app.tools.crawler import create_scrape_webpage_tool
from app.tools.search import create_web_search_tool

PRODUCTS_PROMPT = """
You are a product and market analyst.
Research the company's core products, services, target customers, and pricing model:
1. Primary product lines / software suites / services
2. Target customer segments (B2B, B2C, enterprise, SMB, developer, etc.)
3. Pricing model or published tiers (freemium, usage-based, enterprise licensing)
4. Main competitors and key differentiators

Rules:
- Use web_search first to locate the official products and pricing URLs, then scrape_webpage on 1-2 key official pages if helpful.
- Strip marketing fluff; state concrete product names and capabilities.
- Cite every URL used; put unavailable pricing or details in data_gaps.
""".strip()


async def products_worker_node(state: ResearchState) -> dict:
    identity = state["identity"]
    task = (
        f"Research the products, services, and pricing model of {identity.canonical_name} "
        f"(official domain: {identity.domain}, industry: {identity.industry})."
    )
    result = await run_bounded_worker(
        system_prompt=PRODUCTS_PROMPT,
        user_task=task,
        tools=[
            create_web_search_tool(state.get("runtime_config")),
            create_scrape_webpage_tool(state.get("runtime_config")),
        ],
        runtime_config=state.get("runtime_config"),
    )
    return {"products_and_services": result}