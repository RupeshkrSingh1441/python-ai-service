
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


class LegalRiskAssessment(Base):
    __tablename__ = "legal_risk_assessments"

    __table_args__ = (
        UniqueConstraint(
            "document_id",
            name="uq_legal_risk_document_id"
        ),
    )

    assessment_id = Column(
        String(36),
        primary_key=True,
        default=lambda: str(uuid.uuid4())
    )

    document_id = Column(
        String(36),
        ForeignKey("documents.document_id", ondelete="CASCADE"),
        nullable=False
    )

    overall_risk_level = Column(
        String(20),
        nullable=False
    )

    risk_summary = Column(
        Text,
        nullable=False
    )

    risks = Column(
        JSONB,
        nullable=False
    )

    assessment_status = Column(
        String(30),
        nullable=False,
        default="completed"
    )

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )
