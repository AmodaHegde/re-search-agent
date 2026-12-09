from langgraph.graph import END, START, StateGraph

from app.agents.resolver import resolve_entity_node
from app.agents.synthesizer import synthesizer_node
from app.agents.workers.history import history_worker_node
from app.agents.workers.jobs import jobs_worker_node
from app.agents.workers.products import products_worker_node
from app.agents.workers.reviews import reviews_worker_node
from app.agents.workers.salaries import salaries_worker_node
from app.schemas.graph_state import ResearchState

WORKER_NODES = [
    ("history_worker", history_worker_node),
    ("products_worker", products_worker_node),
    ("jobs_worker", jobs_worker_node),
    ("salaries_worker", salaries_worker_node),
    ("reviews_worker", reviews_worker_node),
]


def build_research_graph():
    builder = StateGraph(ResearchState)

    builder.add_node("resolve_entity", resolve_entity_node)
    builder.add_node("synthesizer", synthesizer_node)

    builder.add_edge(START, "resolve_entity")

    # Parallel fan-out -> fan-in to synthesizer
    for node_name, node_fn in WORKER_NODES:
        builder.add_node(node_name, node_fn)
        builder.add_edge("resolve_entity", node_name)
        builder.add_edge(node_name, "synthesizer")

    builder.add_edge("synthesizer", END)

    return builder.compile()


research_graph = build_research_graph()