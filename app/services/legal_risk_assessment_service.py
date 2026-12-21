
import json
import re

from app.services.chat_service import generate_chat_response


def assess_legal_risks(document_text: str):
    if not document_text or not document_text.strip():
        raise ValueError("Document text cannot be empty")

    document_text = document_text[:20000]

    instructions = """
    You are an enterprise legal document risk assessment assistant.

    Review the supplied agreement and identify potential
    legal and commercial risks.

    Return exactly one valid JSON object with this structure:

    {
        "overall_risk_level": "Low",
        "risk_summary": "Summary of identified risks",
        "risks": [
            {
                "risk_category": "Termination",
                "severity": "Medium",
                "clause": "Relevant clause or missing clause",
                "explanation": "Why this may create a risk",
                "recommended_action": "Suggested action for human review"
            }
        ]
    }

    Rules:
    1. Severity must be Low, Medium or High.
    2. Use only information supported by the document.
    3. Do not invent missing clauses or obligations.
    4. Do not treat every missing clause as a confirmed legal violation.
    5. Explain when a potential risk is based on missing information.
    6. Return an empty risks array if no specific risks are identified.
    7. Overall risk must be Low, Medium or High.
    8. Do not provide definitive legal advice.
    9. Do not use Markdown code fences.
    10. Do not include text before or after the JSON.
    11. Do not assign High severity solely because a clause is missing.
    """

    response = generate_chat_response(
        question="Assess the potential legal and commercial risks in this agreement.",
        context=document_text,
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
        print("\nInvalid AI response:")
        print(repr(response))
        raise ValueError(
            "AI returned invalid JSON for risk assessment"
        ) from exc

    if not isinstance(result, dict):
        raise ValueError("Invalid risk assessment response")

    allowed_levels = {"Low", "Medium", "High"}

    if result.get("overall_risk_level") not in allowed_levels:
        raise ValueError("Invalid overall risk level")

    if not isinstance(result.get("risk_summary"), str):
        raise ValueError("Invalid risk summary")

    risks = result.get("risks")

    if not isinstance(risks, list):
        raise ValueError("Invalid risks collection")

    for risk in risks:
        if not isinstance(risk, dict):
            raise ValueError("Invalid risk item")

        if risk.get("severity") not in allowed_levels:
            raise ValueError("Invalid risk severity")

        for field in (
            "risk_category",
            "clause",
            "explanation",
            "recommended_action"
        ):
            if not isinstance(risk.get(field), str):
                raise ValueError(f"Invalid risk field: {field}")

    return result
