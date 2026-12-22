
import os
import tempfile

from fastapi import (
    APIRouter,
    UploadFile,
    File,
    Depends,
    HTTPException
)

from sqlalchemy.orm import Session
from datetime import datetime, timezone

from app.core.database import get_db
from app.models.document import Document

from app.services.document_service import save_document
from app.services.pdf_extraction_service import extract_pdf_text

from app.services.azure_blob_service import (
    download_blob,
    delete_blob
)
from app.services.document_chunk_service import create_document_chunks
from app.services.chunk_embedding_service import (
    generate_document_embeddings
)

from app.services.semantic_search_service import search_similar_chunks

from pydantic import BaseModel, Field
from app.services.rag_service import answer_document_question
from app.services.document_classification_service import classify_document
from app.services.legal_information_extraction_service import (
    extract_legal_information
)
from app.models.legal_review_report import LegalReviewReport
from app.models.legal_extraction import LegalExtraction
from app.models.legal_risk_assessment import LegalRiskAssessment
from app.services.legal_risk_assessment_service import assess_legal_risks
from app.services.legal_review_report_service import (
    generate_legal_review_report
)
from app.services.legal_review_workflow_service import (
    execute_legal_review_workflow
)

# 2. Router initialization
router = APIRouter(prefix="/api/v1", tags=["Documents"])

class DocumentQuestionRequest(BaseModel):
    question: str = Field(
        ...,
        min_length=3,
        description="Question about the uploaded document"
    )
    top_k: int = Field(default=5, ge=1, le=20)
    document_id: str | None = None


class SemanticSearchRequest(BaseModel):
    query: str = Field(
        ...,
        min_length=3,
        description="Natural language question"
    )
    top_k: int = Field(
        default=5,
        ge=1,
        le=20
    )
    document_id: str | None = None

class ReviewDecisionRequest(BaseModel):
    decision: str = Field(..., description="approved or rejected")
    reviewed_by: str = Field(..., min_length=2, max_length=150)
    reviewer_comments: str = Field(..., min_length=1)

router = APIRouter()


@router.post("/documents/upload")
async def upload_document(
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):

    result = await save_document(file)

    try:

        document = Document(
            document_id=result["document_id"],
            filename=result["filename"],
            storage_path=result["storage_path"],
            file_size=result["file_size"],
            content_type=result["content_type"],
            status=result["status"]
        )

        db.add(document)
        db.commit()
        db.refresh(document)

        return {
            "success": True,
            "message": "Document uploaded and saved successfully",
            "data": {
                "document_id": document.document_id,
                "filename": document.filename,
                "file_size": document.file_size,
                "content_type": document.content_type,
                "status": document.status,
                "uploaded_at": document.uploaded_at
            }
        }

    except Exception:

        db.rollback()

        # Remove Azure blob if database save fails
        try:
            delete_blob(result["blob_name"])
        except Exception:
            pass

        raise HTTPException(
            status_code=500,
            detail="Failed to save document metadata"
        )


@router.get("/documents")
def get_documents(
    db: Session = Depends(get_db)
):

    documents = db.query(Document).order_by(
        Document.uploaded_at.desc()
    ).all()

    return {
        "success": True,
        "total": len(documents),
        "documents": [
            {
                "document_id": doc.document_id,
                "filename": doc.filename,
                "file_size": doc.file_size,
                "content_type": doc.content_type,
                "status": doc.status,
                "uploaded_at": doc.uploaded_at
            }
            for doc in documents
        ]
    }


@router.get("/documents/{document_id}")
def get_document_by_id(
    document_id: str,
    db: Session = Depends(get_db)
):

    document = db.query(Document).filter(
        Document.document_id == document_id
    ).first()

    if not document:
        raise HTTPException(
            status_code=404,
            detail="Document not found"
        )

    return {
        "success": True,
        "data": {
            "document_id": document.document_id,
            "filename": document.filename,
            "file_size": document.file_size,
            "content_type": document.content_type,
            "status": document.status,
            "uploaded_at": document.uploaded_at
        }
    }


@router.post("/documents/{document_id}/extract")
def extract_document(
    document_id: str,
    db: Session = Depends(get_db)
):

    document = db.query(Document).filter(
        Document.document_id == document_id
    ).first()

    if not document:
        raise HTTPException(
            status_code=404,
            detail="Document not found"
        )

    temp_path = None

    try:

        # 1. Download PDF from Azure Blob Storage
        pdf_bytes = download_blob(document.storage_path)

        # 2. Create temporary PDF for existing extraction service
        with tempfile.NamedTemporaryFile(
            suffix=".pdf",
            delete=False
        ) as temp_file:

            temp_file.write(pdf_bytes)
            temp_path = temp_file.name

        # 3. Extract PDF text
        result = extract_pdf_text(temp_path)

        # 4. Update PostgreSQL
        document.extracted_text = (
            result["extracted_text"].replace("\x00", "")
        )

        document.page_count = result["page_count"]
        document.status = result["status"]
        document.processed_at = datetime.now(timezone.utc)

        db.commit()
        db.refresh(document)

        return {
            "success": True,
            "message": "Document processing completed",
            "data": {
                "document_id": document.document_id,
                "filename": document.filename,
                "page_count": document.page_count,
                "status": document.status,
                "extracted_characters": len(
                    document.extracted_text or ""
                ),
                "preview": (
                    document.extracted_text or ""
                )[:500],
                "processed_at": document.processed_at
            }
        }

    except Exception as ex:

        db.rollback()

        raise HTTPException(
            status_code=500,
            detail=f"Document extraction failed: {str(ex)}"
        )

    finally:

        # 5. Remove temporary local PDF
        if temp_path and os.path.exists(temp_path):
            os.remove(temp_path)


@router.get("/documents/{document_id}/text")
def get_extracted_text(
    document_id: str,
    db: Session = Depends(get_db)
):

    document = db.query(Document).filter(
        Document.document_id == document_id
    ).first()

    if not document:
        raise HTTPException(
            status_code=404,
            detail="Document not found"
        )

    if not document.extracted_text:
        raise HTTPException(
            status_code=404,
            detail="No extracted text available. Process the document first."
        )

    return {
        "success": True,
        "document_id": document.document_id,
        "filename": document.filename,
        "page_count": document.page_count,
        "extracted_text": document.extracted_text
    }

@router.post("/documents/{document_id}/chunk")
def chunk_document(
    document_id: str,
    db: Session = Depends(get_db)
):
    document = db.query(Document).filter(
        Document.document_id == document_id
    ).first()

    if not document:
        raise HTTPException(
            status_code=404,
            detail="Document not found"
        )

    if not document.extracted_text:
        raise HTTPException(
            status_code=400,
            detail="Extract document text before chunking"
        )

    try:
        chunks = create_document_chunks(
            db=db,
            document_id=document_id,
            extracted_text=document.extracted_text
        )

        return {
            "message": "Document chunking completed",
            "document_id": document_id,
            "total_chunks": len(chunks),
            "chunks": [
                {
                    "chunk_id": chunk.chunk_id,
                    "chunk_index": chunk.chunk_index,
                    "content": chunk.content
                }
                for chunk in chunks
            ]
        }

    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Failed to create document chunks"
        )

@router.post("/documents/{document_id}/embeddings")
def create_document_embeddings(
    document_id: str,
    db: Session = Depends(get_db)
):
    document = db.query(Document).filter(
        Document.document_id == document_id
    ).first()

    if not document:
        raise HTTPException(
            status_code=404,
            detail="Document not found"
        )

    try:
        result = generate_document_embeddings(
            db=db,
            document_id=document_id
        )

        return {
            "message": "Embedding generation completed",
            **result
        }

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Failed to generate document embeddings"
        )
@router.post("/search/semantic")
def semantic_search(
    request: SemanticSearchRequest,
    db: Session = Depends(get_db)
):
    try:
        results = search_similar_chunks(
            db=db,
            query=request.query,
            top_k=request.top_k,
            document_id=request.document_id
        )

        return {
            "query": request.query,
            "total_results": len(results),
            "results": results
        }

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Semantic search failed"
        )

@router.post("/documents/ask")
def ask_document_question(
    request: DocumentQuestionRequest,
    db: Session = Depends(get_db)
):
    try:
        # Validate optional document ID
        if request.document_id:
            document = db.query(Document).filter(
                Document.document_id == request.document_id
            ).first()

            if not document:
                raise HTTPException(
                    status_code=404,
                    detail="Document not found"
                )

        result = answer_document_question(
            db=db,
            question=request.question,
            top_k=request.top_k,
            document_id=request.document_id
        )

        return result

    except HTTPException:
        raise

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Failed to generate document answer"
        )


@router.post("/documents/{document_id}/classify")
def classify_uploaded_document(
    document_id: str,
    db: Session = Depends(get_db)
):
    document = db.query(Document).filter(
        Document.document_id == document_id
    ).first()

    if not document:
        raise HTTPException(
            status_code=404,
            detail="Document not found"
        )

    if not document.extracted_text:
        raise HTTPException(
            status_code=400,
            detail="Document text has not been extracted"
        )

    try:
        # Run AI classification
        result = classify_document(document.extracted_text)

        # Persist classification results
        document.document_type = result["document_type"]
        document.classification_confidence = result["confidence"]
        document.classification_reason = result["reason"]
        document.classification_status = "completed"
        document.classified_at = datetime.now(timezone.utc)

        db.commit()
        db.refresh(document)

        return {
            "document_id": document.document_id,
            "filename": document.filename,
            "document_type": document.document_type,
            "confidence": document.classification_confidence,
            "reason": document.classification_reason,
            "classification_status": document.classification_status,
            "classified_at": document.classified_at
        }

    except ValueError as error:
        db.rollback()
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    except Exception:
        db.rollback()
        import traceback
        traceback.print_exc()

        raise HTTPException(
            status_code=500,
            detail="Document classification failed"
        )

@router.get("/documents/{document_id}/classification")
def get_document_classification(
    document_id: str,
    db: Session = Depends(get_db)
):
    document = db.query(Document).filter(
        Document.document_id == document_id
    ).first()

    if not document:
        raise HTTPException(
            status_code=404,
            detail="Document not found"
        )

    if document.classification_status != "completed":
        raise HTTPException(
            status_code=404,
            detail="Document classification is not available"
        )

    return {
        "document_id": document.document_id,
        "filename": document.filename,
        "document_type": document.document_type,
        "confidence": document.classification_confidence,
        "reason": document.classification_reason,
        "classification_status": document.classification_status,
        "classified_at": document.classified_at
    }

@router.post("/documents/{document_id}/extract-legal-info")
def extract_document_legal_information(
    document_id: str,
    db: Session = Depends(get_db)
):
    document = db.query(Document).filter(
        Document.document_id == document_id
    ).first()

    if not document:
        raise HTTPException(
            status_code=404,
            detail="Document not found"
        )

    if not document.extracted_text:
        raise HTTPException(
            status_code=400,
            detail="Document text has not been extracted"
        )

    try:
        # Step 1: Extract information using GPT-4.1-mini
        result = extract_legal_information(
            document.extracted_text
        )

        # Step 2: Check whether extraction already exists
        extraction = (
            db.query(LegalExtraction)
            .filter(
                LegalExtraction.document_id == document_id
            )
            .first()
        )

        # Step 3: Create or update the extraction record
        if not extraction:
            extraction = LegalExtraction(
                document_id=document_id
            )
            db.add(extraction)

        extraction.document_type = result["document_type"]
        extraction.party_1 = result["party_1"]
        extraction.party_2 = result["party_2"]
        extraction.effective_date = result["effective_date"]
        extraction.expiry_date = result["expiry_date"]
        extraction.contract_duration = result["contract_duration"]
        extraction.payment_terms = result["payment_terms"]
        extraction.termination_notice = result["termination_notice"]
        extraction.governing_law = result["governing_law"]
        extraction.extraction_status = "completed"

        db.commit()
        db.refresh(extraction)

        return {
            "document_id": document_id,
            "filename": document.filename,
            "extraction_id": extraction.extraction_id,
            "extraction_status": extraction.extraction_status,
            "extracted_information": result
        }

    except ValueError as error:
        db.rollback()
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    except Exception:
        db.rollback()
        import traceback
        traceback.print_exc()

        raise HTTPException(
            status_code=500,
            detail="Legal information extraction failed"
        )

@router.get("/documents/{document_id}/legal-extraction")
def get_document_legal_extraction(
    document_id: str,
    db: Session = Depends(get_db)
):
    # Step 1: Check whether the document exists
    document = db.query(Document).filter(
        Document.document_id == document_id
    ).first()

    if not document:
        raise HTTPException(
            status_code=404,
            detail="Document not found"
        )

    # Step 2: Retrieve saved extraction from PostgreSQL
    extraction = (
        db.query(LegalExtraction)
        .filter(
            LegalExtraction.document_id == document_id
        )
        .first()
    )

    if not extraction:
        raise HTTPException(
            status_code=404,
            detail="Legal information extraction not found"
        )

    # Step 3: Return stored information
    return {
        "document_id": document.document_id,
        "filename": document.filename,
        "extraction_id": extraction.extraction_id,
        "extraction_status": extraction.extraction_status,
        "created_at": extraction.created_at,
        "extracted_information": {
            "document_type": extraction.document_type,
            "party_1": extraction.party_1,
            "party_2": extraction.party_2,
            "effective_date": extraction.effective_date,
            "expiry_date": extraction.expiry_date,
            "contract_duration": extraction.contract_duration,
            "payment_terms": extraction.payment_terms,
            "termination_notice": extraction.termination_notice,
            "governing_law": extraction.governing_law
        }
    }

@router.post("/documents/{document_id}/assess-risks")
def assess_document_risks(
    document_id: str,
    db: Session = Depends(get_db)
):
    document = db.query(Document).filter(
        Document.document_id == document_id
    ).first()

    if not document:
        raise HTTPException(
            status_code=404,
            detail="Document not found"
        )

    if not document.extracted_text:
        raise HTTPException(
            status_code=400,
            detail="Document text is not available for risk assessment"
        )

    try:
        risk_result = assess_legal_risks(document.extracted_text)

        assessment = db.query(LegalRiskAssessment).filter(
            LegalRiskAssessment.document_id == document_id
        ).first()

        if not assessment:
            assessment = LegalRiskAssessment(
                document_id=document_id
            )
            db.add(assessment)

        assessment.overall_risk_level = risk_result["overall_risk_level"]
        assessment.risk_summary = risk_result["risk_summary"]
        assessment.risks = risk_result["risks"]
        assessment.assessment_status = "completed"

        db.commit()
        db.refresh(assessment)

        return {
            "document_id": document_id,
            "assessment_id": assessment.assessment_id,
            "assessment_status": assessment.assessment_status,
            "overall_risk_level": assessment.overall_risk_level,
            "risk_summary": assessment.risk_summary,
            "risks": assessment.risks,
            "created_at": assessment.created_at
        }

    except Exception as exc:
        db.rollback()

        if isinstance(exc, HTTPException):
            raise

        raise HTTPException(
            status_code=500,
            detail=f"Risk assessment failed: {str(exc)}"
        )

@router.get("/documents/{document_id}/risk-assessment")
def get_document_risk_assessment(
    document_id: str,
    db: Session = Depends(get_db)
):
    document = db.query(Document).filter(
        Document.document_id == document_id
    ).first()

    if not document:
        raise HTTPException(
            status_code=404,
            detail="Document not found"
        )

    assessment = db.query(LegalRiskAssessment).filter(
        LegalRiskAssessment.document_id == document_id
    ).first()

    if not assessment:
        raise HTTPException(
            status_code=404,
            detail="Risk assessment not found"
        )

    return {
        "document_id": document_id,
        "filename": document.filename,
        "assessment_id": assessment.assessment_id,
        "assessment_status": assessment.assessment_status,
        "overall_risk_level": assessment.overall_risk_level,
        "risk_summary": assessment.risk_summary,
        "risks": assessment.risks,
        "created_at": assessment.created_at
    }

@router.post("/documents/{document_id}/generate-review-report")
def generate_document_review_report(
    document_id: str,
    db: Session = Depends(get_db)
):
    document = db.query(Document).filter(
        Document.document_id == document_id
    ).first()

    if not document:
        raise HTTPException(
            status_code=404,
            detail="Document not found"
        )

    classification = db.query(Document).filter(
        Document.document_id == document_id
    ).first()

    if not classification or not classification.document_type:
        raise HTTPException(
            status_code=400,
            detail="Document classification not available"
        )

    extraction = db.query(LegalExtraction).filter(
        LegalExtraction.document_id == document_id
    ).first()

    if not extraction:
        raise HTTPException(
            status_code=400,
            detail="Legal information extraction not available"
        )

    risk_assessment = db.query(LegalRiskAssessment).filter(
        LegalRiskAssessment.document_id == document_id
    ).first()

    if not risk_assessment:
        raise HTTPException(
            status_code=400,
            detail="Legal risk assessment not available"
        )

    classification_data = {
        "document_type": document.document_type,
        "confidence": document.classification_confidence,
        "reason": document.classification_reason
    }

    extraction_data = {
        "document_type": extraction.document_type,
        "party_1": extraction.party_1,
        "party_2": extraction.party_2,
        "effective_date": extraction.effective_date,
        "expiry_date": extraction.expiry_date,
        "contract_duration": extraction.contract_duration,
        "payment_terms": extraction.payment_terms,
        "termination_notice": extraction.termination_notice,
        "governing_law": extraction.governing_law
    }

    risk_data = {
        "overall_risk_level": risk_assessment.overall_risk_level,
        "risk_summary": risk_assessment.risk_summary,
        "risks": risk_assessment.risks
    }

    document_data = {
        "document_id": document.document_id,
        "filename": document.filename
    }

    try:
        report_result = generate_legal_review_report(
            document_data=document_data,
            classification_data=classification_data,
            extraction_data=extraction_data,
            risk_data=risk_data
        )

        report = db.query(LegalReviewReport).filter(
            LegalReviewReport.document_id == document_id
        ).first()

        if not report:
            report = LegalReviewReport(
                document_id=document_id
            )
            db.add(report)

        report.executive_summary = report_result["executive_summary"]
        report.document_overview = report_result["document_overview"]
        report.report_data = report_result
        report.report_status = "completed"

        db.commit()
        db.refresh(report)

        return {
            "document_id": document_id,
            "report_id": report.report_id,
            "report_status": report.report_status,
            "human_review_status": report.human_review_status,
            "executive_summary": report.executive_summary,
            "document_overview": report.document_overview,
            "report": report.report_data,
            "created_at": report.created_at
        }

    except Exception as exc:
        db.rollback()

        raise HTTPException(
            status_code=500,
            detail=f"Legal review report generation failed: {str(exc)}"
        )

@router.get("/documents/{document_id}/review-report")
def get_legal_review_report(
    document_id: str,
    db: Session = Depends(get_db)
):
    document = db.query(Document).filter(
        Document.document_id == document_id
    ).first()

    if not document:
        raise HTTPException(
            status_code=404,
            detail="Document not found"
        )

    report = db.query(LegalReviewReport).filter(
        LegalReviewReport.document_id == document_id
    ).first()

    if not report:
        raise HTTPException(
            status_code=404,
            detail="Legal review report not found"
        )

    return {
        "document_id": document.document_id,
        "filename": document.filename,
        "report_id": report.report_id,
        "report_status": report.report_status,
        "human_review_status": report.human_review_status,
        "executive_summary": report.executive_summary,
        "document_overview": report.document_overview,
        "report": report.report_data,
        "created_at": report.created_at
    }

@router.post("/documents/{document_id}/review")
def review_legal_document(
    document_id: str,
    request: ReviewDecisionRequest,
    db: Session = Depends(get_db)
):
    decision = request.decision.strip().lower()

    if decision not in {"approved", "rejected"}:
        raise HTTPException(
            status_code=400,
            detail="Decision must be approved or rejected"
        )

    report = db.query(LegalReviewReport).filter(
        LegalReviewReport.document_id == document_id
    ).first()

    if not report:
        raise HTTPException(
            status_code=404,
            detail="Legal review report not found"
        )

    if report.report_status != "completed":
        raise HTTPException(
            status_code=400,
            detail="Only completed reports can be reviewed"
        )

    if report.human_review_status != "pending":
        raise HTTPException(
            status_code=409,
            detail="This report has already been reviewed"
        )

    try:
        report.human_review_status = decision
        report.reviewed_by = request.reviewed_by.strip()
        report.reviewer_comments = request.reviewer_comments.strip()
        report.reviewed_at = datetime.now(timezone.utc)

        db.commit()
        db.refresh(report)

        return {
            "document_id": document_id,
            "report_id": report.report_id,
            "report_status": report.report_status,
            "human_review_status": report.human_review_status,
            "reviewed_by": report.reviewed_by,
            "reviewer_comments": report.reviewer_comments,
            "reviewed_at": report.reviewed_at,
            "message": f"Legal review report {decision} successfully"
        }

    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Failed to update legal review status"
        )

@router.get("/documents/{document_id}/review-status")
def get_legal_review_status(
    document_id: str,
    db: Session = Depends(get_db)
):
    document = db.query(Document).filter(
        Document.document_id == document_id
    ).first()

    if not document:
        raise HTTPException(
            status_code=404,
            detail="Document not found"
        )

    report = db.query(LegalReviewReport).filter(
        LegalReviewReport.document_id == document_id
    ).first()

    if not report:
        raise HTTPException(
            status_code=404,
            detail="Legal review report not found"
        )

    return {
        "document_id": document_id,
        "filename": document.filename,
        "report_id": report.report_id,
        "report_status": report.report_status,
        "human_review_status": report.human_review_status,
        "reviewed_by": report.reviewed_by,
        "reviewer_comments": report.reviewer_comments,
        "reviewed_at": report.reviewed_at
    }

@router.post("/documents/{document_id}/execute-legal-review")
def execute_document_legal_review(
    document_id: str,
    db: Session = Depends(get_db)
):
    # 1. Retrieve document
    document = db.query(Document).filter(
        Document.document_id == document_id
    ).first()

    if not document:
        raise HTTPException(
            status_code=404,
            detail="Document not found"
        )

    if not document.extracted_text or not document.extracted_text.strip():
        raise HTTPException(
            status_code=400,
            detail="Extracted document text is not available"
        )

    # 2. Execute LangGraph
    try:
        result = execute_legal_review_workflow(
            document_id=document.document_id,
            filename=document.filename,
            document_text=document.extracted_text
        )

    except RuntimeError as exc:
        raise HTTPException(
            status_code=502,
            detail=str(exc)
        )

    # 3. Check workflow status
    if result.get("workflow_status") != "completed":
        raise HTTPException(
            status_code=422,
            detail={
                "message": "Legal review workflow failed",
                "failed_step": result.get("failed_step"),
                "error": result.get("error_message")
            }
        )

    classification = result["classification_result"]
    extraction = result["extraction_result"]
    risk = result["risk_assessment_result"]
    review_report = result["review_report_result"]

    try:
        # 4. Update document classification
        document.document_type = classification["document_type"]
        document.classification_confidence = classification["confidence"]
        document.classification_reason = classification["reason"]
        document.classification_status = "completed"
        document.classified_at = datetime.now(timezone.utc)

        # 5. Save legal extraction
        extraction_record = db.query(LegalExtraction).filter(
            LegalExtraction.document_id == document_id
        ).first()

        if not extraction_record:
            extraction_record = LegalExtraction(
                document_id=document_id
            )
            db.add(extraction_record)

        extraction_fields = [
            "document_type",
            "party_1",
            "party_2",
            "effective_date",
            "expiry_date",
            "contract_duration",
            "payment_terms",
            "termination_notice",
            "governing_law"
        ]

        for field in extraction_fields:
            setattr(extraction_record, field, extraction[field])

        extraction_record.extraction_status = "completed"

        # 6. Save risk assessment
        risk_record = db.query(LegalRiskAssessment).filter(
            LegalRiskAssessment.document_id == document_id
        ).first()

        if not risk_record:
            risk_record = LegalRiskAssessment(
                document_id=document_id
            )
            db.add(risk_record)

        risk_record.overall_risk_level = risk["overall_risk_level"]
        risk_record.risk_summary = risk["risk_summary"]
        risk_record.risks = risk["risks"]
        risk_record.assessment_status = "completed"

        # 7. Save consolidated review report
        report_record = db.query(LegalReviewReport).filter(
            LegalReviewReport.document_id == document_id
        ).first()

        if not report_record:
            report_record = LegalReviewReport(
                document_id=document_id
            )
            db.add(report_record)

        report_record.executive_summary = (
            review_report["executive_summary"]
        )

        report_record.document_overview = (
            review_report["document_overview"]
        )

        report_record.report_data = review_report
        report_record.report_status = "completed"

        # A regenerated report requires a fresh human review.
        report_record.human_review_status = "pending"
        report_record.reviewed_by = None
        report_record.reviewer_comments = None
        report_record.reviewed_at = None

        # 8. Commit all database changes together
        db.commit()
        db.refresh(report_record)

        return {
            "document_id": document_id,
            "filename": document.filename,
            "workflow_status": result["workflow_status"],
            "current_step": result["current_step"],
            "classification": classification,
            "extraction": extraction,
            "risk_assessment": risk,
            "report_id": report_record.report_id,
            "report_status": report_record.report_status,
            "human_review_status": report_record.human_review_status,
            "executive_summary": report_record.executive_summary
        }

    except Exception as exc:
        db.rollback()

        raise HTTPException(
            status_code=500,
            detail=f"Failed to save workflow results: {str(exc)}"
        )

