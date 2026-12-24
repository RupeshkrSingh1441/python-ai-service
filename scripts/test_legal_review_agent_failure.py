from unittest.mock import patch

from app.workflows.legal_review_graph import legal_review_graph

initial_state = {
    "document_id": "test-failure-001",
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

with patch(
    "app.workflows.legal_review_nodes.classify_document",
    side_effect=RuntimeError("Simulated Azure OpenAI service failure")
):
    result = legal_review_graph.invoke(initial_state)

print("\n========== AGENT FAILURE TEST ==========")
print("Workflow Status:", result.get("workflow_status"))
print("Failed Step:", result.get("failed_step"))
print("Error:", result.get("error_message"))

assert result.get("workflow_status") == "failed"
assert result.get("failed_step") == "classification"
assert "Simulated Azure OpenAI service failure" in result.get("error_message", "")

print("\nAgent exception handling test passed!")