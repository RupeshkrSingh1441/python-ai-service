
import uuid
from pathlib import Path

from fastapi import UploadFile, HTTPException

from app.services.azure_blob_service import upload_blob, delete_blob


MAX_FILE_SIZE = 10 * 1024 * 1024  # 10 MB


async def save_document(file: UploadFile):

    if not file.filename:
        raise HTTPException(
            status_code=400,
            detail="Filename is required"
        )

    if Path(file.filename).suffix.lower() != ".pdf":
        raise HTTPException(
            status_code=400,
            detail="Only PDF files are allowed"
        )

    document_id = str(uuid.uuid4())

    # Unique Azure Blob path
    blob_name = f"documents/{document_id}.pdf"

    total_size = 0
    file_content = bytearray()
    first_chunk = True
    uploaded = False

    try:
        while True:

            chunk = await file.read(1024 * 1024)

            if not chunk:
                break

            total_size += len(chunk)

            if total_size > MAX_FILE_SIZE:
                raise HTTPException(
                    status_code=413,
                    detail="File size cannot exceed 10 MB"
                )

            # Validate actual PDF signature
            if first_chunk:

                if not chunk.startswith(b"%PDF-"):
                    raise HTTPException(
                        status_code=400,
                        detail="Invalid PDF file content"
                    )

                first_chunk = False

            file_content.extend(chunk)

        if total_size == 0:
            raise HTTPException(
                status_code=400,
                detail="Empty files are not allowed"
            )

        # Upload PDF to Azure Blob Storage
        azure_result = upload_blob(
            blob_name=blob_name,
            file_data=bytes(file_content),
            content_type="application/pdf"
        )

        uploaded = True

        return {
            "document_id": document_id,
            "filename": file.filename,
            "storage_path": blob_name,
            "blob_name": blob_name,
            "file_size": total_size,
            "content_type": "application/pdf",
            "status": "uploaded"
        }

    except HTTPException:
        raise

    except Exception as ex:

        # Clean up Azure blob if upload completed
        # but a subsequent operation failed.
        if uploaded:
            try:
                delete_blob(blob_name)
            except Exception:
                pass

        raise HTTPException(
            status_code=500,
            detail=f"Azure document upload failed: {str(ex)}"
        )

    finally:
        await file.close()
