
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

import time

from openai import (
    APIConnectionError,
    APITimeoutError,
    RateLimitError,
    InternalServerError
)

def handle_agent_error(state: dict, step_name: str, exc: Exception) -> dict:
    error_message = f"{type(exc).__name__}: {str(exc)}"

    print(f"[{step_name}] Failed: {error_message}")

    return {
        "workflow_status": "failed",
        "failed_step": step_name,
        "error_message": error_message,
        "current_step": f"{step_name}_failed"
    }

def classification_agent(state: dict) -> dict:
    print("[Classification Agent] Started")

    def execute(state):
        document_text = state.get("document_text")

        if not document_text or not document_text.strip():
            raise ValueError("Document text is empty or missing")

        result = classify_document(document_text)

        return {
            "classification_result": result,
            "current_step": "classification_completed"
        }

    return execute_with_retry(execute, state, "classification")


def extraction_agent(state: dict) -> dict:
    print("[Extraction Agent] Started")

    def execute(state):
        document_text = state.get("document_text")

        if not document_text or not document_text.strip():
            raise ValueError("Document text is empty or missing")

        result = extract_legal_information(document_text)

        return {
            "extraction_result": result,
            "current_step": "extraction_completed"
        }

    return execute_with_retry(execute, state, "extraction")

def risk_assessment_agent(state: dict) -> dict:
    print("[Risk Assessment Agent] Started")

    def execute(state):
        document_text = state.get("document_text")

        if not document_text or not document_text.strip():
            raise ValueError("Document text is empty or missing")

        result = assess_legal_risks(document_text)

        return {
            "risk_assessment_result": result,
            "current_step": "risk_assessment_completed"
        }

    return execute_with_retry(execute, state, "risk_assessment")


def report_generation_agent(state: dict) -> dict:
    print("[Report Generation Agent] Started")

    def execute(state):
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

        return {
            "review_report_result": result,
            "current_step": "report_generation_completed",
            "workflow_status": "completed"
        }

    return execute_with_retry(execute, state, "report_generation")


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

MAX_RETRIES = 2
RETRY_DELAY_SECONDS = 2

def execute_with_retry(agent_function, state: dict, step_name: str):
    retry_count = 0

    while True:
        try:
            result = agent_function(state)

            return {
                **result,
                "retry_count": retry_count
            }

        except (
            APIConnectionError,
            APITimeoutError,
            RateLimitError,
            InternalServerError
        ) as exc:

            if retry_count >= MAX_RETRIES:
                error_result = handle_agent_error(
                    state,
                    step_name,
                    exc
                )

                return {
                    **error_result,
                    "retry_count": retry_count
                }

            retry_count += 1

            print(
                f"[{step_name}] Transient error. "
                f"Retry {retry_count}/{MAX_RETRIES} "
                f"after {RETRY_DELAY_SECONDS} seconds."
            )

            time.sleep(RETRY_DELAY_SECONDS)

        except Exception as exc:
            error_result = handle_agent_error(
                state,
                step_name,
                exc
            )

            return {
                **error_result,
                "retry_count": retry_count
            }
