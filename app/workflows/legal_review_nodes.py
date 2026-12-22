
from app.services.document_classification_service import (
    classify_document
)

from app.services.legal_information_extraction_service import (
    extract_legal_information
)

from app.services.legal_risk_assessment_service import (
    assess_legal_risks
)

from app.services.legal_review_report_service import (
    generate_legal_review_report
)


def classification_agent(state: dict) -> dict:
    """
    Classifies the uploaded legal document.
    """

    print("\n[Classification Agent] Started")

    document_text = state.get("document_text")

    if not document_text:
        raise ValueError("Document text is missing")

    result = classify_document(document_text)

    print("[Classification Agent] Completed")
    print("Document Type:", result["document_type"])

    return {
        "classification_result": result,
        "current_step": "classification_completed"
    }


def extraction_agent(state: dict) -> dict:
    """
    Extracts structured legal information.
    """

    print("\n[Extraction Agent] Started")

    document_text = state.get("document_text")

    if not document_text:
        raise ValueError("Document text is missing")

    result = extract_legal_information(document_text)

    print("[Extraction Agent] Completed")
    print("Document Type:", result.get("document_type"))

    return {
        "extraction_result": result,
        "current_step": "extraction_completed"
    }

def risk_assessment_agent(state: dict) -> dict:
    """
    Identifies potential legal and commercial risks.
    """

    print("\n[Risk Assessment Agent] Started")

    document_text = state.get("document_text")

    if not document_text:
        raise ValueError("Document text is missing")

    result = assess_legal_risks(document_text)

    print("[Risk Assessment Agent] Completed")
    print("Overall Risk:", result["overall_risk_level"])

    return {
        "risk_assessment_result": result,
        "current_step": "risk_assessment_completed"
    }


def report_generation_agent(state: dict) -> dict:
    """
    Generates the consolidated legal review report.
    """

    print("\n[Report Generation Agent] Started")

    classification_result = state.get("classification_result")
    extraction_result = state.get("extraction_result")
    risk_result = state.get("risk_assessment_result")

    if not classification_result:
        raise ValueError("Classification result is missing")

    if not extraction_result:
        raise ValueError("Extraction result is missing")

    if not risk_result:
        raise ValueError("Risk assessment result is missing")

    document_data = {
        "document_id": state.get("document_id"),
        "filename": state.get("filename")
    }

    result = generate_legal_review_report(
        document_data=document_data,
        classification_data=classification_result,
        extraction_data=extraction_result,
        risk_data=risk_result
    )

    print("[Report Generation Agent] Completed")

    return {
        "review_report_result": result,
        "current_step": "report_generation_completed",
        "workflow_status": "completed"
    }


def validate_document_agent(state: dict) -> dict:
    print("\n[Document Validation Agent] Started")

    document_text = state.get("document_text")

    if not document_text or not document_text.strip():
        return {
            "workflow_status": "failed",
            "error_message": "Document text is empty or missing",
            "failed_step": "document_validation"
        }

    print("[Document Validation Agent] Completed")

    return {
        "workflow_status": "running",
        "current_step": "document_validation_completed",
        "error_message": None
    }


def workflow_error_agent(state: dict) -> dict:
    print("\n[Workflow Error Agent] Started")

    print("Failed Step:", state.get("failed_step"))
    print("Error:", state.get("error_message"))

    return {
        "workflow_status": "failed",
        "current_step": "workflow_failed"
    }


