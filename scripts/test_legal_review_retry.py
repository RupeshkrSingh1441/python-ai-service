from unittest.mock import patch, MagicMock

from openai import APITimeoutError

from app.workflows.legal_review_nodes import classification_agent


state = {
    "document_id": "test-retry-001",
    "filename": "sample_service_agreement.pdf",
    "document_text": "This is a sample service agreement.",
    "workflow_status": "running",
    "retry_count": 0
}

successful_result = {
    "document_type": "Service Agreement",
    "confidence": 0.98,
    "reason": "Service agreement identified."
}

# Create a mock HTTP request object
mock_request = MagicMock()
mock_request.headers = {}

timeout_error = APITimeoutError(request=mock_request)

with patch(
    "app.workflows.legal_review_nodes.classify_document",
    side_effect=[
        timeout_error,
        successful_result
    ]
) as mock_classify:

    with patch(
        "app.workflows.legal_review_nodes.time.sleep"
    ):
        result = classification_agent(state)


print("\n========== RETRY TEST RESULT ==========")
print("Classification:", result.get("classification_result"))
print("Retry Count:", result.get("retry_count"))
print("Mock Calls:", mock_classify.call_count)

assert result.get("classification_result") == successful_result
assert result.get("retry_count") == 1
assert mock_classify.call_count == 2

print("\nRetry mechanism test passed!")