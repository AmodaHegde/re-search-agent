import asyncio
import json

from langchain_core.messages import HumanMessage, SystemMessage

from app.core.llm import get_synthesizer_llm
from app.schemas.dossier import CompanyDossier
from app.schemas.graph_state import ResearchState

SYNTHESIZER_PROMPT = """
You are a senior research editor assembling a final CompanyDossier.
Reconcile conflicting facts across the five worker reports, remove boilerplate,
preserve ONLY URLs from the inputs, and keep explicit data_gaps.
""".strip()


async def synthesizer_node(state: ResearchState) -> dict:
    print(" -> Starting synthesizer...")
    payload = {
        "identity": state["identity"].model_dump(),
        "history_and_details": state["history_and_details"].model_dump(),
        "products_and_services": state["products_and_services"].model_dump(),
        "jobs": state["jobs"].model_dump(),
        "salaries": state["salaries"].model_dump(),
        "reviews": state["reviews"].model_dump(),
    }

    try:
        structured_llm = get_synthesizer_llm(state.get("runtime_config")).with_structured_output(CompanyDossier)
        dossier: CompanyDossier = await asyncio.wait_for(
            structured_llm.ainvoke(
                [
                    SystemMessage(content=SYNTHESIZER_PROMPT),
                    HumanMessage(content=json.dumps(payload, indent=2)),
                ]
            ),
            # timeout=60.0,
        )
        return {"dossier": dossier}
    except Exception as exc:
        print(f" -> Synthesizer skipped ({type(exc).__name__}: {exc}); using raw worker outputs.")
        return {
            "dossier": CompanyDossier(
                identity=state["identity"],
                history_and_details=state["history_and_details"],
                products_and_services=state["products_and_services"],
                jobs=state["jobs"],
                salaries=state["salaries"],
                reviews=state["reviews"],
            )
        }