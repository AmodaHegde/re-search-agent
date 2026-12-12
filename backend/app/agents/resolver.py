from langchain_core.messages import HumanMessage, SystemMessage

from app.core.llm import get_worker_llm
from app.schemas.dossier import CompanyIdentity
from app.schemas.graph_state import ResearchState
from app.tools.search import run_tavily_search

RESOLVER_SYSTEM_PROMPT = """
You are a corporate entity disambiguation assistant.
Given a user's company query and web search results, extract the canonical company identity:
- canonical_name: Official company name
- domain: Primary corporate domain (e.g., 'stripe.com', without https://)
- headquarters: City, State/Country
- industry: Concise primary industry
- parent_company: Parent company name if it is a subsidiary, else null
- ticker: Stock ticker if publicly traded, else null

Rely strictly on the provided search results. Never fabricate a domain or ticker.
""".strip()


async def resolve_entity_node(state: ResearchState) -> dict:
    raw_query = state["raw_query"]
    runtime_config = state.get("runtime_config")
    search_context = await run_tavily_search(
        query=f"{raw_query} official website headquarters parent company",
        max_results=5,
        runtime_config=runtime_config,
    )

    structured_llm = get_worker_llm(runtime_config).with_structured_output(CompanyIdentity)
    identity: CompanyIdentity = await structured_llm.ainvoke(
        [
            SystemMessage(content=RESOLVER_SYSTEM_PROMPT),
            HumanMessage(
                content=f"Company query: {raw_query}\n\nSearch Results:\n{search_context}"
            ),
        ]
    )
    return {"identity": identity}