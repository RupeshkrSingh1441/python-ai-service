
from app.services.legal_risk_assessment_service import (
    assess_legal_risks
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

result = assess_legal_risks(sample_document)

print("\nLegal Risk Assessment:\n")
print("Overall Risk:", result["overall_risk_level"])
print("Summary:", result["risk_summary"])

for index, risk in enumerate(result["risks"], start=1):
    print(f"\nRisk {index}")
    print("Category:", risk["risk_category"])
    print("Severity:", risk["severity"])
    print("Clause:", risk["clause"])
    print("Explanation:", risk["explanation"])
    print("Recommended Action:", risk["recommended_action"])
