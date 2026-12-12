import time
from collections.abc import AsyncIterable

from fastapi import APIRouter, Query, Request
from fastapi.sse import EventSourceResponse, ServerSentEvent
from pydantic import BaseModel, Field

from app.agents.graph import research_graph
from app.services.cache import get_cached_dossier, save_cached_dossier

router = APIRouter(prefix="/api/research", tags=["research"])


class RuntimeConfig(BaseModel):
    google_api_key: str = ""
    tavily_api_key: str = ""
    firecrawl_api_key: str = ""
    aws_access_key_id: str = ""
    aws_secret_access_key: str = ""
    aws_region: str = ""
    worker_model: str = ""
    synthesizer_model: str = ""
    max_worker_steps: int | None = None


class ResearchRequest(BaseModel):
    company: str = Field(min_length=1)
    refresh: bool = False
    config: RuntimeConfig = RuntimeConfig()


@router.get("/stream", response_class=EventSourceResponse)
async def stream_company_research(
    request: Request,
    company: str = Query(..., min_length=1, description="Company name to research"),
    refresh: bool = Query(False, description="Bypass cache and run fresh research"),
) -> AsyncIterable[ServerSentEvent]:
    start = time.perf_counter()

    if not refresh:
        cached = await get_cached_dossier(company)
        if cached is not None:
            yield ServerSentEvent(
                event="dossier",
                data={
                    "elapsed_sec": round(time.perf_counter() - start, 2),
                    "cached": True,
                    "dossier": cached,
                },
            )
            yield ServerSentEvent(
                event="done",
                data={"elapsed_sec": round(time.perf_counter() - start, 2), "cached": True},
            )
            return

    yield ServerSentEvent(
        event="started",
        data={"company": company, "message": f"Starting research for {company}"},
    )

    try:
        async for event in research_graph.astream(
            {"raw_query": company, "runtime_config": {}},
            stream_mode="updates",
        ):
            if await request.is_disconnected():
                break

            for node_name, output in event.items():
                elapsed = round(time.perf_counter() - start, 1)

                if node_name == "synthesizer" and "dossier" in output:
                    dossier_dict = output["dossier"].model_dump(mode="json")
                    domain = dossier_dict["identity"]["domain"]
                    await save_cached_dossier(company, domain, dossier_dict)

                    yield ServerSentEvent(
                        event="dossier",
                        data={
                            "elapsed_sec": elapsed,
                            "cached": False,
                            "dossier": dossier_dict,
                        },
                    )
                elif node_name == "resolve_entity" and "identity" in output:
                    yield ServerSentEvent(
                        event="node_done",
                        data={
                            "node": node_name,
                            "elapsed_sec": elapsed,
                            "identity": output["identity"].model_dump(mode="json"),
                        },
                    )
                else:
                    yield ServerSentEvent(
                        event="node_done",
                        data={"node": node_name, "elapsed_sec": elapsed},
                    )

        yield ServerSentEvent(
            event="done",
            data={"elapsed_sec": round(time.perf_counter() - start, 1), "cached": False},
        )

    except Exception as exc:
        yield ServerSentEvent(
            event="error",
            data={"error": f"{type(exc).__name__}: {exc}"},
        )


@router.post("/stream", response_class=EventSourceResponse)
async def stream_company_research_with_config(
    request: ResearchRequest,
    http_request: Request,
) -> AsyncIterable[ServerSentEvent]:
    start = time.perf_counter()
    runtime_config = request.config.model_dump(exclude_none=True)

    if not request.refresh:
        cached = await get_cached_dossier(request.company)
        if cached is not None:
            yield ServerSentEvent(
                event="dossier",
                data={
                    "elapsed_sec": round(time.perf_counter() - start, 2),
                    "cached": True,
                    "dossier": cached,
                },
            )
            yield ServerSentEvent(
                event="done",
                data={"elapsed_sec": round(time.perf_counter() - start, 2), "cached": True},
            )
            return

    yield ServerSentEvent(
        event="started",
        data={"company": request.company, "message": f"Starting research for {request.company}"},
    )

    try:
        async for event in research_graph.astream(
            {"raw_query": request.company, "runtime_config": runtime_config},
            stream_mode="updates",
        ):
            if await http_request.is_disconnected():
                break

            for node_name, output in event.items():
                elapsed = round(time.perf_counter() - start, 1)

                if node_name == "synthesizer" and "dossier" in output:
                    dossier_dict = output["dossier"].model_dump(mode="json")
                    domain = dossier_dict["identity"]["domain"]
                    await save_cached_dossier(request.company, domain, dossier_dict)

                    yield ServerSentEvent(
                        event="dossier",
                        data={
                            "elapsed_sec": elapsed,
                            "cached": False,
                            "dossier": dossier_dict,
                        },
                    )
                elif node_name == "resolve_entity" and "identity" in output:
                    yield ServerSentEvent(
                        event="node_done",
                        data={
                            "node": node_name,
                            "elapsed_sec": elapsed,
                            "identity": output["identity"].model_dump(mode="json"),
                        },
                    )
                else:
                    yield ServerSentEvent(
                        event="node_done",
                        data={"node": node_name, "elapsed_sec": elapsed},
                    )

        yield ServerSentEvent(
            event="done",
            data={"elapsed_sec": round(time.perf_counter() - start, 1), "cached": False},
        )
    except Exception as exc:
        yield ServerSentEvent(
            event="error",
            data={"error": f"{type(exc).__name__}: {exc}"},
        )