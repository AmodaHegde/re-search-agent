import asyncio
import json
import sys
import time
from pathlib import Path

from app.agents.graph import research_graph


async def main(company_name: str) -> None:
    start = time.perf_counter()
    print(f"Starting full 5-pillar research for: {company_name}\n")

    final_state: dict = {}
    async for event in research_graph.astream(
        {"raw_query": company_name},
        stream_mode="updates",
    ):
        for node_name, output in event.items():
            elapsed = time.perf_counter() - start
            print(f"[{elapsed:5.1f}s] DONE -> {node_name}")
            final_state.update(output)

    dossier = final_state["dossier"]
    out_file = Path(f"dossier_{dossier.identity.domain.replace('.', '_')}.json")
    out_file.write_text(dossier.model_dump_json(indent=2), encoding="utf-8")

    print(f"\nSaved full dossier to: {out_file.resolve()}")
    print(json.dumps(dossier.model_dump(mode="json"), indent=2))


if __name__ == "__main__":
    query = sys.argv[1] if len(sys.argv) > 1 else "Stripe"
    asyncio.run(main(query))