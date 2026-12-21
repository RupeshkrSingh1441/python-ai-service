
import uuid
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]

sys.path.insert(0, str(PROJECT_ROOT))

from app.services.azure_blob_service import (
    check_container_connection,
    upload_blob,
    download_blob,
    delete_blob
)


def main():

    print("Checking Azure Blob Storage connection...")

    # 1. Check container connection
    result = check_container_connection()

    print("Connection successful:", result)

    # 2. Upload a test PDF-like file
    blob_name = f"tests/{uuid.uuid4()}.pdf"

    sample_data = b"%PDF-1.4\nAzure Blob Storage test\n%%EOF"

    upload_result = upload_blob(
        blob_name=blob_name,
        file_data=sample_data
    )

    print("Upload successful:", upload_result["blob_name"])

    # 3. Download and verify
    downloaded_data = download_blob(blob_name)

    assert downloaded_data == sample_data

    print("Download successful")
    print("File content verified")

    # 4. Delete test blob
    delete_blob(blob_name)

    print("Test blob deleted successfully")

    print("All Azure Blob Storage tests passed!")


if __name__ == "__main__":
    main()
