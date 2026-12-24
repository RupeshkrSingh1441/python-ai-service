
from langgraph.graph import StateGraph, START, END

from app.workflows.legal_review_state import LegalReviewState

from app.workflows.legal_review_nodes import (
    validate_document_agent,
    classification_agent,
    extraction_agent,
    risk_assessment_agent,
    report_generation_agent,
    workflow_error_agent
)

from app.core.langgraph_checkpointer import initialize_checkpointer


def route_after_validation(state: dict) -> str:
    if state.get("workflow_status") == "failed":
        return "error_handler"

    return "classification"


def route_after_classification(state: dict) -> str:
    if state.get("workflow_status") == "failed":
        return "error_handler"

    if not state.get("classification_result"):
        return "error_handler"

    return "extraction"


def route_after_extraction(state: dict) -> str:
    if state.get("workflow_status") == "failed":
        return "error_handler"

    if not state.get("extraction_result"):
        return "error_handler"

    return "risk_assessment"


def route_after_risk_assessment(state: dict) -> str:
    if state.get("workflow_status") == "failed":
        return "error_handler"

    if not state.get("risk_assessment_result"):
        return "error_handler"

    return "report_generation"


def route_after_report(state: dict) -> str:
    if state.get("workflow_status") == "failed":
        return "error_handler"

    if not state.get("review_report_result"):
        return "error_handler"

    return END


def build_legal_review_graph(checkpointer=None):

    workflow = StateGraph(LegalReviewState)

    workflow.add_node("validation", validate_document_agent)
    workflow.add_node("classification", classification_agent)
    workflow.add_node("extraction", extraction_agent)
    workflow.add_node("risk_assessment", risk_assessment_agent)
    workflow.add_node("report_generation", report_generation_agent)
    workflow.add_node("error_handler", workflow_error_agent)

    workflow.add_edge(START, "validation")

    workflow.add_conditional_edges(
        "validation",
        route_after_validation,
        {
            "classification": "classification",
            "error_handler": "error_handler"
        }
    )

    workflow.add_conditional_edges(
        "classification",
        route_after_classification,
        {
            "extraction": "extraction",
            "error_handler": "error_handler"
        }
    )

    workflow.add_conditional_edges(
        "extraction",
        route_after_extraction,
        {
            "risk_assessment": "risk_assessment",
            "error_handler": "error_handler"
        }
    )

    workflow.add_conditional_edges(
        "risk_assessment",
        route_after_risk_assessment,
        {
            "report_generation": "report_generation",
            "error_handler": "error_handler"
        }
    )

    workflow.add_conditional_edges(
        "report_generation",
        route_after_report,
        {
            "error_handler": "error_handler",
            END: END
        }
    )

    workflow.add_edge("error_handler", END)

    return workflow.compile(checkpointer=checkpointer)


# Initialize PostgreSQL checkpointer
checkpointer = initialize_checkpointer()

# Compile graph with persistent checkpoint storage
legal_review_graph = build_legal_review_graph(checkpointer)
