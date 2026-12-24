
from fastapi import FastAPI

from app.api.routes import router
from app.core.database import engine, Base
from app.core.langgraph_checkpointer import (
    initialize_checkpointer,
    close_checkpointer
)

from app.models.document import Document
from app.models.document_chunk import DocumentChunk
from app.models.chunk_embedding import ChunkEmbedding
from app.models.legal_extraction import LegalExtraction
from app.models.legal_risk_assessment import LegalRiskAssessment
from app.models.legal_review_report import LegalReviewReport


app = FastAPI(
    title="Legal AI Platform",
    description="Enterprise Legal Document Intelligence API",
    version="1.0.0"
)


@app.on_event("startup")
def startup_event():

    # Initialize application database tables
    Base.metadata.create_all(bind=engine)

    # Initialize LangGraph PostgreSQL checkpointer
    initialize_checkpointer()

    print("Legal AI Platform started successfully")
    print("LangGraph PostgreSQL checkpointer initialized")


@app.on_event("shutdown")
def shutdown_event():

    # Close LangGraph PostgreSQL connection pool
    close_checkpointer()

    print("LangGraph PostgreSQL connection pool closed")


app.include_router(
    router,
    prefix="/api/v1"
)


@app.get("/")
async def root():

    return {
        "message": "Legal AI Platform API is running",
        "status": "success"
    }


@app.get("/health")
async def health_check():

    return {
        "status": "healthy",
        "service": "legal-ai-service"
    }
