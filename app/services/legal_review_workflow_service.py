
from app.workflows.legal_review_graph import legal_review_graph


def execute_legal_review_workflow(
    document_id: str,
    filename: str,
    document_text: str
):
    initial_state = {
        "document_id": document_id,
        "filename": filename,
        "document_text": document_text,
        "workflow_status": "running",
        "current_step": "initialized",
        "classification_result": None,
        "extraction_result": None,
        "risk_assessment_result": None,
        "review_report_result": None,
        "error_message": None,
        "failed_step": None,
        "retry_count": 0
    }

    try:
        # Unique checkpoint thread for each document
        config = {
            "configurable": {
                "thread_id": document_id
            }
        }

        # Execute LangGraph workflow
        final_state = legal_review_graph.invoke(
            initial_state,
            config=config
        )

        return final_state

    except Exception as exc:
        raise RuntimeError(
            f"Legal review workflow execution failed: {str(exc)}"
        ) from exc
