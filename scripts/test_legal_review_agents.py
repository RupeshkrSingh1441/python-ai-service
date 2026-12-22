
from app.workflows.legal_review_state import LegalReviewState

from app.workflows.legal_review_nodes import (
    classification_agent,
    extraction_agent
)


sample_document = """
SERVICE AGREEMENT

This agreement is between ABC Technologies Pvt Ltd
and XYZ Corporation.

The agreement becomes effective on 1 January 2027
and remains valid for 12 months.

Payments shall be made monthly.

Either party may terminate this agreement by providing
30 days written notice.

This agreement is governed by the laws of Maharashtra, India.
"""


initial_state: LegalReviewState = {
    "document_id": "900f5346-1fd9-4cdd-aa87-7718355221f7",
    "filename": "sample_service_agreement.pdf",
    "document_text": sample_document,
    "workflow_status": "running",
    "current_step": "initialized"
}


print("\n========== CLASSIFICATION AGENT ==========")

classification_result = classification_agent(initial_state)

initial_state.update(classification_result)

print("\nClassification Result:")
print(initial_state["classification_result"])


print("\n========== EXTRACTION AGENT ==========")

extraction_result = extraction_agent(initial_state)

initial_state.update(extraction_result)

print("\nExtraction Result:")
print(initial_state["extraction_result"])


print("\n========== WORKFLOW STATE ==========")

print("Current Step:", initial_state["current_step"])
print("Workflow Status:", initial_state["workflow_status"])

print("\nBoth agents executed successfully!")
