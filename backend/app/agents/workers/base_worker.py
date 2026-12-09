import asyncio
from typing import Sequence

from langchain_core.messages import BaseMessage, HumanMessage, SystemMessage, ToolMessage
from langchain_core.tools import BaseTool

from app.core.config import settings
from app.core.llm import get_worker_llm
from app.schemas.dossier import PillarResult

_LLM_SEMAPHORE = asyncio.Semaphore(3)

async def _paced_invoke(runnable, messages: list[BaseMessage]):
    async with _LLM_SEMAPHORE:
        response = await runnable.ainvoke(messages)
        await asyncio.sleep(1.5)  # smooths out per-minute request bursts
        return response

async def run_bounded_worker(
    system_prompt: str,
    user_task: str,
    tools: Sequence[BaseTool],
    max_steps: int | None = None,
) -> PillarResult:
    """
    Executes a bounded tool-calling loop and compiles findings into a strict PillarResult.
    """
    steps = max_steps or settings.max_worker_steps
    llm = get_worker_llm()
    llm_with_tools = llm.bind_tools(tools)
    tool_map = {t.name: t for t in tools}

    messages: list[BaseMessage] = [
        SystemMessage(content=system_prompt),
        HumanMessage(content=user_task),
    ]

    try:
        for _ in range(steps):
            ai_msg = await _paced_invoke(llm_with_tools, messages)
            messages.append(ai_msg)

            if not ai_msg.tool_calls:
                break

            # Execute all tool calls requested in this turn concurrently
            async def _invoke(tc: dict) -> ToolMessage:
                tool_fn = tool_map.get(tc["name"])
                if not tool_fn:
                    return ToolMessage(
                        content=f"Unknown tool: {tc['name']}",
                        tool_call_id=tc["id"],
                    )
                try:
                    result = await tool_fn.ainvoke(tc["args"])
                    return ToolMessage(content=str(result), tool_call_id=tc["id"])
                except Exception as exc:
                    return ToolMessage(
                        content=f"Tool error ({type(exc).__name__}): {exc}",
                        tool_call_id=tc["id"],
                    )

            tool_messages = await asyncio.gather(*(_invoke(tc) for tc in ai_msg.tool_calls))
            messages.extend(tool_messages)

        # Final pass: convert gathered evidence into a strictly validated PillarResult
        messages.append(
            HumanMessage(
                content=(
                    "Now synthesize everything gathered above into the required structured output. "
                    "Only include URLs that appeared in tool outputs. "
                    "List any missing facts explicitly in data_gaps."
                )
            )
        )
        structured_llm = llm.with_structured_output(PillarResult)
        return await _paced_invoke(structured_llm, messages)

    except Exception as exc:
        return PillarResult(
            summary="Research worker failed before completing.",
            key_points=[],
            metrics={},
            sources=[],
            data_gaps=[f"Worker exception ({type(exc).__name__}): {exc}"],
        )