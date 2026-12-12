from app.agents.workers.base_worker import run_bounded_worker
from app.schemas.graph_state import ResearchState
from app.tools.search import create_web_search_tool

HISTORY_PROMPT = """
You are a corporate research analyst specializing in company history and fundamentals.
Use web_search to gather verified facts about:
1. Founding year, founders, and headquarters
2. Major historical milestones, acquisitions, or pivots
3. Ownership structure (public/private), funding rounds or market cap, and approximate headcount
4. Current CEO / key leadership

Rules:
- Keep searches targeted (2 to 4 queries max).
- Cite every source URL you rely on.
- Never guess revenue, valuation, or headcount; put unavailable items in data_gaps.
""".strip()


async def history_worker_node(state: ResearchState) -> dict:
    identity = state["identity"]
    task = (
        f"Research the company details and history for {identity.canonical_name} "
        f"(domain: {identity.domain}, HQ: {identity.headquarters}, industry: {identity.industry})."
    )
    result = await run_bounded_worker(
        system_prompt=HISTORY_PROMPT,
        user_task=task,
        tools=[create_web_search_tool(state.get("runtime_config"))],
        runtime_config=state.get("runtime_config"),
    )
    return {"history_and_details": result}