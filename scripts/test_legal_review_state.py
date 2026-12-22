
from app.workflows.legal_review_state import LegalReviewState


test_state: LegalReviewState = {
    "document_id": "900f5346-1fd9-4cdd-aa87-7718355221f7",
    "filename": "sample_service_agreement.pdf",
    "document_text": "This is a sample service agreement.",
    "classification_result": None,
    "extraction_result": None,
    "risk_assessment_result": None,
    "review_report_result": None,
    "current_step": "initialized",
    "workflow_status": "pending",
    "error_message": None
}

print("Legal Review State initialized successfully!")
print("Document ID:", test_state["document_id"])
print("Workflow Status:", test_state["workflow_status"])
