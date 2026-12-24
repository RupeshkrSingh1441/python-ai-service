from app.workflows.legal_review_graph import legal_review_graph

initial_state = {
    "document_id": "test-document",
    "filename": "empty.pdf",
    "document_text": "",
    "workflow_status": "running",
    "current_step": "initialized",
    "classification_result": None,
    "extraction_result": None,
    "risk_assessment_result": None,
    "review_report_result": None,
    "error_message": None,
    "failed_step": None
}

config = {
    "configurable": {
        "thread_id": "test-legal-review-failure-001"
    }
}

result = legal_review_graph.invoke(
    initial_state,
    config=config
)

print("\n========== FAILURE TEST ==========")
print("Workflow Status:", result["workflow_status"])
print("Failed Step:", result["failed_step"])
print("Error:", result["error_message"])

assert result["workflow_status"] == "failed"
assert result["failed_step"] == "document_validation"

print("\nFailure routing test passed!")