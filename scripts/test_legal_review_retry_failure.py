from unittest.mock import patch, MagicMock

from openai import APITimeoutError

from app.workflows.legal_review_nodes import classification_agent


state = {
    "document_id": "test-retry-failure-001",
    "filename": "sample_service_agreement.pdf",
    "document_text": "This is a sample service agreement.",
    "workflow_status": "running",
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
        result = classification_agent(state)


print("\n========== RETRY FAILURE TEST ==========")
print("Workflow Status:", result.get("workflow_status"))
print("Failed Step:", result.get("failed_step"))
print("Error:", result.get("error_message"))
print("Retry Count:", result.get("retry_count"))
print("Mock Calls:", mock_classify.call_count)

assert result.get("workflow_status") == "failed"
assert result.get("failed_step") == "classification"
assert result.get("retry_count") == 2
assert mock_classify.call_count == 3

print("\nRetry exhaustion test passed!")