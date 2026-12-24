from unittest.mock import patch, MagicMock

from openai import APITimeoutError

from app.workflows.legal_review_graph import legal_review_graph


initial_state = {
    "document_id": "test-graph-retry-001",
    "filename": "sample_service_agreement.pdf",
    "document_text": "This is a sample service agreement.",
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

mock_request = MagicMock()
mock_request.headers = {}

timeout_error = APITimeoutError(request=mock_request)

with patch(
    "app.workflows.legal_review_nodes.classify_document",
    side_effect=[
        timeout_error,
        timeout_error,
        timeout_error
    ]
) as mock_classify:

    with patch(
        "app.workflows.legal_review_nodes.time.sleep"
    ):
        result = legal_review_graph.invoke(initial_state)


print("\n========== LANGGRAPH RETRY FAILURE ==========")
print("Workflow Status:", result.get("workflow_status"))
print("Failed Step:", result.get("failed_step"))
print("Retry Count:", result.get("retry_count"))
print("Error:", result.get("error_message"))
print("Classification Calls:", mock_classify.call_count)

assert result.get("workflow_status") == "failed"
assert result.get("failed_step") == "classification"
assert result.get("retry_count") == 2
assert mock_classify.call_count == 3

assert result.get("extraction_result") is None
assert result.get("risk_assessment_result") is None
assert result.get("review_report_result") is None

print("\nComplete LangGraph retry failure test passed!")