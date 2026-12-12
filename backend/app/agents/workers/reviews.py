from app.agents.workers.base_worker import run_bounded_worker
from app.schemas.graph_state import ResearchState
from app.tools.search import create_web_search_tool

REVIEWS_PROMPT = """
You are a corporate reputation and workplace sentiment analyst.
Research both employee reviews and customer reviews for the company, keeping them clearly separated:
1. Employee Sentiment (Glassdoor, AmbitionBox, Blind, Reddit): overall rating out of 5 if found, top pros (culture, pay, WLB), and recurring cons
2. Customer / Product Sentiment (G2, Trustpilot, Reddit): overall product perception, strengths, and common complaints

Rules:
- Put aggregate scores in metrics (e.g., {"glassdoor_rating": "3.9/5", "g2_rating": "4.4/5"}) only when directly observed in search results.
- Clearly distinguish employee feedback from customer feedback in summary and key_points.
- Record any missing rating platforms in data_gaps.
""".strip()


async def reviews_worker_node(state: ResearchState) -> dict:
    identity = state["identity"]
    task = (
        f"Research employee reviews and customer product reviews for {identity.canonical_name} "
        f"(domain: {identity.domain}, industry: {identity.industry})."
    )
    result = await run_bounded_worker(
        system_prompt=REVIEWS_PROMPT,
        user_task=task,
        tools=[create_web_search_tool(state.get("runtime_config"))],
        runtime_config=state.get("runtime_config"),
    )
    return {"reviews": result}