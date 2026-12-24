
from typing import TypedDict, Optional, Any


class LegalReviewState(TypedDict, total=False):

    # Input document information
    document_id: str
    filename: str
    document_text: str

    # Classification agent output
    classification_result: Optional[dict[str, Any]]

    # Legal information extraction agent output
    extraction_result: Optional[dict[str, Any]]

    # Legal risk assessment agent output
    risk_assessment_result: Optional[dict[str, Any]]

    # Legal review report agent output
    review_report_result: Optional[dict[str, Any]]

    # Workflow execution tracking
    current_step: str
    workflow_status: str
    error_message: Optional[str]
    failed_step: Optional[str]
    
    retry_count: int
    
