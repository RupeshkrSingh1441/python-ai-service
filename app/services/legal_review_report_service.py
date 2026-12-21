
import json
import re

from app.services.chat_service import generate_chat_response


def generate_legal_review_report(
    document_data: dict,
    classification_data: dict,
    extraction_data: dict,
    risk_data: dict
):
    if not document_data:
        raise ValueError("Document data cannot be empty")

    if not classification_data:
        raise ValueError("Classification data cannot be empty")

    if not extraction_data:
        raise ValueError("Extraction data cannot be empty")

    if not risk_data:
        raise ValueError("Risk assessment data cannot be empty")

    review_context = {
        "document": document_data,
        "classification": classification_data,
        "extracted_information": extraction_data,
        "risk_assessment": risk_data
    }

    context = json.dumps(review_context, indent=2, ensure_ascii=False)

    instructions = """
    You are an enterprise legal document review assistant.

    Generate a consolidated legal review report using only
    the supplied document information, classification,
    extracted information and risk assessment.

    Return exactly one valid JSON object using this structure:

    {
        "executive_summary": "Overall summary of the document review",
        "document_overview": "Description of the document",
        "key_terms": [
            {
                "term": "Contract duration",
                "details": "12 months"
            }
        ],
        "risk_overview": "Summary of identified legal and commercial risks",
        "recommendations": [
            "Recommendation for human legal review"
        ],
        "review_notes": "Important limitations or missing information",
        "human_review_required": true
    }

    Rules:
    1. Use only information present in the supplied context.
    2. Do not invent contract clauses, dates, parties or obligations.
    3. Preserve the original risk levels from the risk assessment.
    4. Include important contract terms and identified risks.
    5. Clearly distinguish confirmed contract details from
       potential risks and missing information.
    6. Do not treat potential risks as confirmed legal violations.
    7. Do not provide definitive legal advice.
    8. Human legal review is required.
    9. Return valid JSON only, without Markdown code fences.
    10. Do not include text before or after the JSON.
    """

    response = generate_chat_response(
        question="Generate a consolidated legal review report.",
        context=context,
        instructions=instructions
    )

    try:
        cleaned_response = response.strip()

        cleaned_response = re.sub(
            r"^```(?:json)?\s*",
            "",
            cleaned_response,
            flags=re.IGNORECASE
        )

        cleaned_response = re.sub(
            r"\s*```$",
            "",
            cleaned_response
        )

        result = json.loads(cleaned_response)

    except (json.JSONDecodeError, AttributeError) as exc:
        print("Invalid AI report response:", repr(response))
        raise ValueError(
            "AI returned invalid JSON for legal review report"
        ) from exc

    if not isinstance(result, dict):
        raise ValueError("Invalid legal review report")

    required_fields = [
        "executive_summary",
        "document_overview",
        "key_terms",
        "risk_overview",
        "recommendations",
        "review_notes",
        "human_review_required"
    ]

    for field in required_fields:
        if field not in result:
            raise ValueError(f"Missing report field: {field}")

    for field in (
        "executive_summary",
        "document_overview",
        "risk_overview",
        "review_notes"
    ):
        if not isinstance(result[field], str):
            raise ValueError(f"Invalid report field: {field}")

    if not isinstance(result["key_terms"], list):
        raise ValueError("Invalid key_terms collection")

    for item in result["key_terms"]:
        if (
            not isinstance(item, dict)
            or not isinstance(item.get("term"), str)
            or not isinstance(item.get("details"), str)
        ):
            raise ValueError("Invalid key term")

    if not isinstance(result["recommendations"], list):
        raise ValueError("Invalid recommendations collection")

    if not all(
        isinstance(item, str)
        for item in result["recommendations"]
    ):
        raise ValueError("Invalid recommendation")

    if not isinstance(result["human_review_required"], bool):
        raise ValueError("Invalid human review status")

    return result
