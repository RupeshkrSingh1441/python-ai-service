
import json

from app.services.chat_service import generate_chat_response

ALLOWED_CATEGORIES = {
    "NDA",
    "Employment Agreement",
    "Service Agreement",
    "Vendor Agreement",
    "Lease Agreement",
    "Other"
}

def classify_document(document_text: str):

    if not document_text or not document_text.strip():
        raise ValueError("Document text cannot be empty")

    # Limit initial classification context
    document_text = document_text[:15000]

    instructions = """
    You are an enterprise legal document classification assistant.

    Classify the supplied document into exactly one category:

    NDA
    Employment Agreement
    Service Agreement
    Vendor Agreement
    Lease Agreement
    Other

    Use only the supplied document content.

    If the document does not match a legal agreement category,
    classify it as Other.

    Return ONLY valid JSON, without Markdown code fences,
    using this exact structure:

    {
        "document_type": "Other",
        "confidence": 0.95,
        "reason": "Explanation of classification"
    }

    Confidence must be a number between 0 and 1.
    Do not invent document details.
    """

    response = generate_chat_response(
        question="Classify this uploaded document.",
        context=document_text,
        instructions=instructions
    )

    try:
        result = json.loads(response)
    except json.JSONDecodeError:
        raise ValueError(
            "AI returned an invalid classification response"
        )

    if not isinstance(result, dict):
        raise ValueError("Invalid classification response")

    document_type = result.get("document_type")
    confidence = result.get("confidence")
    reason = result.get("reason")

    if document_type not in ALLOWED_CATEGORIES:
        raise ValueError("Invalid document category returned")

    if (
        isinstance(confidence, bool)
        or not isinstance(confidence, (int, float))
        or not 0 <= confidence <= 1
    ):
        raise ValueError("Invalid confidence value")

    if not isinstance(reason, str) or not reason.strip():
        raise ValueError("Invalid classification explanation")

    return {
        "document_type": document_type,
        "confidence": confidence,
        "reason": reason
    }