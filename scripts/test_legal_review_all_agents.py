
from app.workflows.legal_review_state import LegalReviewState

from app.workflows.legal_review_nodes import (
    classification_agent,
    extraction_agent,
    risk_assessment_agent,
    report_generation_agent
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


state: LegalReviewState = {
    "document_id": "900f5346-1fd9-4cdd-aa87-7718355221f7",
    "filename": "sample_service_agreement.pdf",
    "document_text": sample_document,
    "workflow_status": "running",
    "current_step": "initialized"
}


agents = [
    classification_agent,
    extraction_agent,
    risk_assessment_agent,
    report_generation_agent
]


for agent in agents:
    result = agent(state)
    state.update(result)


print("\n========== FINAL WORKFLOW RESULT ==========")

print("Workflow Status:", state["workflow_status"])
print("Current Step:", state["current_step"])

print("\nDocument Type:")
print(state["classification_result"]["document_type"])

print("\nOverall Risk:")
print(state["risk_assessment_result"]["overall_risk_level"])

print("\nExecutive Summary:")
print(
    state["review_report_result"]["executive_summary"]
)

print("\nAll four agents executed successfully!")
