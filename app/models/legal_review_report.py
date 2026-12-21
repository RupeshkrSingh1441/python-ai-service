
import uuid

from sqlalchemy import (
    Column,
    String,
    Text,
    DateTime,
    ForeignKey,
    UniqueConstraint,
    func
)
from sqlalchemy.dialects.postgresql import JSONB

from app.core.database import Base


class LegalReviewReport(Base):
    __tablename__ = "legal_review_reports"

    __table_args__ = (
        UniqueConstraint(
            "document_id",
            name="uq_legal_review_report_document_id"
        ),
    )

    report_id = Column(
        String(36),
        primary_key=True,
        default=lambda: str(uuid.uuid4())
    )

    document_id = Column(
        String(36),
        ForeignKey("documents.document_id", ondelete="CASCADE"),
        nullable=False
    )

    executive_summary = Column(
        Text,
        nullable=False
    )

    document_overview = Column(
        Text,
        nullable=False
    )

    report_data = Column(
        JSONB,
        nullable=False
    )

    report_status = Column(
        String(30),
        nullable=False,
        default="completed"
    )

    human_review_status = Column(
        String(30),
        nullable=False,
        default="pending"
    )

    reviewed_by = Column(
        String(150),
        nullable=True
    )

    reviewer_comments = Column(
        Text,
        nullable=True
    )

    reviewed_at = Column(
        DateTime(timezone=True),
        nullable=True
   )

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )
