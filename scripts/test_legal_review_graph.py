
from app.workflows.legal_review_graph import legal_review_graph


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


initial_state = {
    "document_id": "900f5346-1fd9-4cdd-aa87-7718355221f7",
    "filename": "sample_service_agreement.pdf",
    "document_text": sample_document,
    "workflow_status": "running",
    "current_step": "initialized",
    "classification_result": None,
    "extraction_result": None,
    "risk_assessment_result": None,
    "review_report_result": None,
    "error_message": None
}


print("\n========== LANGGRAPH EXECUTION ==========\n")

config = {
    "configurable": {
        "thread_id": "test-legal-review-001"
    }
}

final_state = legal_review_graph.invoke(
    initial_state,
    config=config
)

print("\n========== FINAL GRAPH RESULT ==========\n")

print("Workflow Status:", final_state["workflow_status"])

print("Document Type:",
      final_state["classification_result"]["document_type"])

print("Overall Risk:",
      final_state["risk_assessment_result"]["overall_risk_level"])

print("\nExecutive Summary:")
print(final_state["review_report_result"]["executive_summary"])

print("\nLangGraph workflow executed successfully!")
