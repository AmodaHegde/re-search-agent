from app.agents.workers.base_worker import run_bounded_worker
from app.schemas.graph_state import ResearchState
from app.tools.crawler import create_scrape_webpage_tool
from app.tools.search import create_web_search_tool

JOBS_PROMPT = """
You are a talent market researcher.
Research current hiring activity and open roles for the company:
1. Active hiring departments (e.g., Engineering, Data Science, Sales, Operations)
2. Example open job titles and primary hiring locations (note remote/hybrid policies if stated)
3. Official careers page URL or ATS board (Greenhouse, Lever, Workday, Ashby)
4. Recent hiring trends (expansion, hiring freeze, or recent layoffs if reported)

Rules:
- Search for the official careers page and ATS listings (e.g., site:boards.greenhouse.io or site:jobs.lever.co).
- Only report roles/locations backed by search or scraped pages; put exact open-role counts in data_gaps if not verifiable.
""".strip()


async def jobs_worker_node(state: ResearchState) -> dict:
    identity = state["identity"]
    task = (
        f"Research open jobs, careers page, and hiring trends for {identity.canonical_name} "
        f"(domain: {identity.domain}, HQ: {identity.headquarters})."
    )
    result = await run_bounded_worker(
        system_prompt=JOBS_PROMPT,
        user_task=task,
        tools=[
            create_web_search_tool(state.get("runtime_config")),
            create_scrape_webpage_tool(state.get("runtime_config")),
        ],
        runtime_config=state.get("runtime_config"),
    )
    return {"jobs": result}