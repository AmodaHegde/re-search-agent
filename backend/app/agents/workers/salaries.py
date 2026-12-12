from app.agents.workers.base_worker import run_bounded_worker
from app.schemas.graph_state import ResearchState
from app.tools.search import create_web_search_tool

SALARIES_PROMPT = """
You are a compensation analyst.
Research employee compensation ranges for the company across key roles (e.g., Software Engineer, Data Scientist, Product Manager, or core industry roles):
1. Typical base salary / total compensation ranges by role and seniority
2. Equity / RSU / bonus structure if publicly reported
3. Clearly tag the region and currency for every range (e.g., USD for US roles, INR/LPA for India roles)

Rules:
- Use targeted web_search queries referencing Levels.fyi, Glassdoor, AmbitionBox, and H1B salary data.
- Never invent salary figures. If compensation data is sparse or private, state that clearly in data_gaps.
""".strip()


async def salaries_worker_node(state: ResearchState) -> dict:
    identity = state["identity"]
    task = (
        f"Research salary ranges and compensation structure at {identity.canonical_name} "
        f"(domain: {identity.domain}, HQ: {identity.headquarters})."
    )
    result = await run_bounded_worker(
        system_prompt=SALARIES_PROMPT,
        user_task=task,
        tools=[create_web_search_tool(state.get("runtime_config"))],
        runtime_config=state.get("runtime_config"),
    )
    return {"salaries": result}