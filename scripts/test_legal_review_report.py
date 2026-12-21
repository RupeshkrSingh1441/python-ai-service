
from app.services.legal_review_report_service import (
    generate_legal_review_report
)

document_data = {
    "filename": "sample_service_agreement.pdf",
    "document_id": "900f5346-1fd9-4cdd-aa87-7718355221f7"
}

classification_data = {
    "document_type": "Service Agreement",
    "confidence": 0.98,
    "reason": "The document contains service and payment terms."
}

extraction_data = {
    "document_type": "Service Agreement",
    "party_1": "ABC Technologies Pvt Ltd",
    "party_2": "XYZ Corporation",
    "effective_date": "1 January 2027",
    "expiry_date": None,
    "contract_duration": "12 months",
    "payment_terms": "Monthly payments",
    "termination_notice": "30 days written notice",
    "governing_law": "Laws of Maharashtra, India"
}

risk_data = {
    "overall_risk_level": "Medium",
    "risk_summary": "Potential risks in scope, payment, termination, confidentiality and dispute resolution.",
    "risks": [
        {
            "risk_category": "Payment Terms",
            "severity": "Medium",
            "explanation": "Payment details need clarification.",
            "recommended_action": "Specify payment schedule."
        },
        {
            "risk_category": "Termination",
            "severity": "Low",
            "explanation": "Post-termination responsibilities are unclear.",
            "recommended_action": "Define post-termination obligations."
        }
    ]
}

result = generate_legal_review_report(
    document_data=document_data,
    classification_data=classification_data,
    extraction_data=extraction_data,
    risk_data=risk_data
)

print("\n========== LEGAL REVIEW REPORT ==========\n")

print("Executive Summary:")
print(result["executive_summary"])

print("\nDocument Overview:")
print(result["document_overview"])

print("\nKey Terms:")
for item in result["key_terms"]:
    print(f"- {item['term']}: {item['details']}")

print("\nRisk Overview:")
print(result["risk_overview"])

print("\nRecommendations:")
for item in result["recommendations"]:
    print(f"- {item}")

print("\nReview Notes:")
print(result["review_notes"])

print("\nHuman Review Required:")
print(result["human_review_required"])
