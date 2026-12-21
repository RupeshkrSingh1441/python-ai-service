
import json

from app.services.chat_service import generate_chat_response


def extract_legal_information(document_text: str):

    if not document_text or not document_text.strip():
        raise ValueError("Document text cannot be empty")

    # Limit initial input size
    document_text = document_text[:20000]

    instructions = """
    You are an enterprise legal document information extraction assistant.

    Extract information strictly from the supplied document.

    Return ONLY valid JSON using this exact structure:

    {
        "document_type": null,
        "party_1": null,
        "party_2": null,
        "effective_date": null,
        "expiry_date": null,
        "contract_duration": null,
        "payment_terms": null,
        "termination_notice": null,
        "governing_law": null
    }

    Rules:
    1. Do not invent or assume missing information.
    2. Use null when information is not available.
    3. Preserve dates as written in the document.
    4. Extract the actual contracting parties.
    5. Do not confuse witnesses or signatories with contract parties.
    6. Return valid JSON only, without Markdown.
    7. Do not provide legal advice.
    """

    response = generate_chat_response(
        question="Extract structured legal information from this document.",
        context=document_text,
        instructions=instructions
    )

    try:
        result = json.loads(response)
    except json.JSONDecodeError:
        raise ValueError(
            "AI returned invalid JSON for legal information extraction"
        )

    expected_fields = {
        "document_type",
        "party_1",
        "party_2",
        "effective_date",
        "expiry_date",
        "contract_duration",
        "payment_terms",
        "termination_notice",
        "governing_law"
    }

    if not isinstance(result, dict):
        raise ValueError("Invalid extraction response")

    if set(result.keys()) != expected_fields:
        raise ValueError("Unexpected extraction response fields")

    for key, value in result.items():
        if value is not None and not isinstance(value, str):
            raise ValueError(f"Invalid value for {key}")

    return result
