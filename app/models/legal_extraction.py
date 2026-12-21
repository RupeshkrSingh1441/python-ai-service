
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

from app.core.database import Base


class LegalExtraction(Base):

    __tablename__ = "legal_extractions"

    __table_args__ = (
        UniqueConstraint(
            "document_id",
            name="uq_legal_extractions_document_id"
        ),
    )

    extraction_id = Column(
        String(36),
        primary_key=True,
        default=lambda: str(uuid.uuid4())
    )

    document_id = Column(
        String(36),
        ForeignKey("documents.document_id", ondelete="CASCADE"),
        nullable=False
    )

    document_type = Column(String(100), nullable=True)

    party_1 = Column(String(255), nullable=True)

    party_2 = Column(String(255), nullable=True)

    effective_date = Column(String(100), nullable=True)

    expiry_date = Column(String(100), nullable=True)

    contract_duration = Column(String(100), nullable=True)

    payment_terms = Column(Text, nullable=True)

    termination_notice = Column(String(255), nullable=True)

    governing_law = Column(String(255), nullable=True)

    extraction_status = Column(
        String(30),
        nullable=False,
        default="completed"
    )

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )
