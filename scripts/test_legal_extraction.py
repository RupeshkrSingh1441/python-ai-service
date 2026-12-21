
from app.services.legal_information_extraction_service import (
    extract_legal_information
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

result = extract_legal_information(sample_document)

print("\nExtracted Legal Information:\n")

for key, value in result.items():
    print(f"{key}: {value}")
