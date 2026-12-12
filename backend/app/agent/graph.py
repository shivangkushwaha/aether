
from langgraph.graph import StateGraph, START, END

from app.agent.state import SupportState

from app.agent.nodes import (
    classify_intent,
    lookup_order,
    retrieve_knowledge,
    generate_response,
    handle_ticket_workflow,
)


def route_intent(state: SupportState) -> str:
    intent = state.get("intent")

    if intent == "order_status":
        return "lookup_order"

    if intent in {
        "create_ticket",
        "ticket_confirm",
        "ticket_cancel",
    }:
        return "handle_ticket_workflow"

    return "retrieve_knowledge"


def build_support_graph():
    workflow = StateGraph(SupportState)

    workflow.add_node("classify_intent", classify_intent)
    workflow.add_node("lookup_order", lookup_order)
    workflow.add_node("retrieve_knowledge", retrieve_knowledge)
    workflow.add_node("generate_response", generate_response)
    workflow.add_node(
        "handle_ticket_workflow",
        handle_ticket_workflow,
    )

    workflow.add_edge(START, "classify_intent")

    workflow.add_conditional_edges(
        "classify_intent",
        route_intent,
        {
            "lookup_order": "lookup_order",
            "retrieve_knowledge": "retrieve_knowledge",
            "handle_ticket_workflow": "handle_ticket_workflow",
        },
    )

    workflow.add_edge("lookup_order", "generate_response")
    workflow.add_edge("retrieve_knowledge", "generate_response")

    workflow.add_edge("generate_response", END)
    workflow.add_edge("handle_ticket_workflow", END)

    return workflow.compile()


support_graph = build_support_graph()
